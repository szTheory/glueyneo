# Phase 14: CPU and board coverage for the new titles - Research

**Researched:** 2026-12-15
**Domain:** Owned MC68000 instruction-subset admission and MVS board coverage for the newly admitted titles
**Confidence:** HIGH for the observed controls and the first The Last Blade fault; MEDIUM for the remaining The Last Blade fault chain

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Drive all three newly admitted titles (Last Resort, Neo Bomberman,
  The Last Blade) through bounded deterministic native schedules using the
  existing `mvs_qualify` `--active-frames`/`--frame-inputs` path, reusing the
  prepared Last Resort and Neo Bomberman schedules where they already reach the
  in-game window and adding a bounded The Last Blade boot/attract/start
  schedule. — **Reversibility:** reversible — schedules and private receipts
  are local, ignored files.
- **D-02:** Implement only CPU/board behavior that an observed first-fault site
  requires, with positive, neighbor and boundary regressions and a manual or
  pinned-MAME oracle reference; do not speculatively complete instruction
  families. — **Reversibility:** costly — the admitted subset and its inventory
  are carried forward into later phases and releases, so a wrong shape is
  re-proved later.
- **D-03:** Keep the recorded `MOVEA.W`/`SUBA.L` forms and their existing tests
  as regression controls; add coverage only for newly observed forms or
  addressing modes, and never remove or relax an admitted row to make a route
  pass. — **Reversibility:** costly — the subset rows, ORACLE entries and
  inventory identities are consumed by the owned-CPU qualification.
- **D-04:** The Last Blade depth is bounded boot/attract/start plus a fixed
  active-frame window for coverage only. Reaching gameplay is recorded as
  observed evidence, not a new playable-route acceptance claim. — **Reversibility:**
  reversible — the claim stays bounded to CPU/board coverage.
- **D-05:** No foreground RetroArch launch is required for this phase; native
  `mvs_qualify` and frontend-free `replay_route` evidence are sufficient. If a
  later plan needs a frontend claim, it must add an explicit user-confirmed
  host-readiness gate. — **Reversibility:** reversible — evidence can be
  regenerated.
- **D-06:** Private coverage receipts and the extended first-fault ledger live
  under ignored `build/phase14/` and stay path-free; failed or incomplete runs
  are preserved, and no private media, captures or personal paths enter Git.
- **D-07:** Acceptance requires every observed first-fault site to be resolved
  or explicitly deferred with evidence, the owned CPU/board CTests and the
  deterministic replays to pass, and the rights/inventory cascade to be
  refreshed after any tracked source change.

### Decided autonomously
- [Scope] Q: "Which titles does CPU-01 cover?" → Selected: "All three newly admitted titles (Last Resort, Neo Bomberman, The Last Blade)" — CPU-01 names the newly admitted titles, and all three manifests were accepted in Phase 11.
- [Implementation] Q: "Fault-driven or spec-complete?" → Selected: "Fault-driven only, with regressions for each observed site" — the phase is bounded and evidence-driven; speculative family completion is out of scope.
- [Depth] Q: "Does The Last Blade need a playable route?" → Selected: "No — bounded coverage only" — PLAY-03/PLAY-04 are the only playable-route requirements and are already complete.
- [Regression] Q: "New harness or existing suite?" → Selected: "Extend the existing owned_cpu CTest suite, ORACLE, subset and inventory" — avoids a second coverage framework.
- [Frontend] Q: "Any foreground run?" → Selected: "None for this phase" — native and replay evidence preserve the coverage claim without host-session risk.

### Claude's Discretion
- The exact active-frame horizon and input windows for The Last Blade, and
  whether to reuse the Last Resort/Neo Bomberman schedules verbatim or shorten
  them for coverage, are frozen at plan time from observed first-fault evidence.
  There is no runtime calibration run; if a schedule does not reach the intended
  window, it is adjusted offline with tests and a regenerated replay.

### Deferred Ideas (OUT OF SCOPE)
- A The Last Blade playable route with video/audio acceptance — not a v0.4 requirement; a later phase if desired.
- Speculative completion of full MC68000 instruction families — out of scope; fault-driven only.
- Foreground RetroArch gameplay qualification for The Last Blade — Phase 15 or later, and only with a user-confirmed host gate.
- Broad roster/game-library compatibility — out of scope for v0.4.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| CPU-01 | The owned CPU and board behavior required by the newly admitted titles (including the recorded `MOVEA.W`/`SUBA.L` coverage and the observed first-fault sites) is implemented, bounded and regression-tested. | Observed native controls for Last Resort and Neo Bomberman (3600/3600 active frames, no fault) and one decoded The Last Blade first fault (`MOVE.W (d8,PC,Xn),(xxx).L`, opcode `0x33FB`). The exact extension point, reusable PC-index resolver, timing derivation, test pattern, inventory/rights cascade and bounded discovery protocol are documented below. |
</phase_requirements>

## Summary

Bounded native discovery on 2026-12-15 produced a clean split. Last Resort and Neo Bomberman both complete the prepared 3600-active-frame schedules with no unsupported event (`status: active_frames_completed`, `start_observed: true`). The Last Blade faults during its own boot code, before the BIOS attract/start verdict is reached: PC `0x2D1E`, opcode `0x33FB`, component `main_cpu`, stage `execute`, reason `internal_failure`, underlying status `owned_cpu_unsupported_opcode`, at emulated cycle 57,422,936 after 6,810,709 completed main instructions. Board counters on that receipt are clean (`mame_unmapped_write_count: 0`, `mame_watchdog_reset_count: 0`).

Opcode `0x33FB` decodes to `MOVE.W (d8,PC,Xn),(xxx).L`: a word MOVE with a brief PC-indexed source and an absolute-long destination. The owned memory-to-memory MOVE family deliberately requires **both** endpoints to be data-alterable EAs, and PC-indexed (mode 7, register 3) is not data-alterable, so the instruction falls through to the unsupported fault. The source side can reuse the existing `resolve_memory_to_register_source_ea` PC-relative/brief-index resolver; the destination side can reuse `resolve_data_alterable_memory_ea`. The UM Rev. 9.1 Table 8-2 matrix recorded in ORACLE row 537 gives 26 clocks for a brief-indexed source to absolute-long destination (5 word reads, 1 write).

Because the fault occurs before the attract verdict, The Last Blade has not yet begun its bounded active window, and the number of further boot-path faults is unknown. The plan must therefore be an iterative, bounded discovery loop: implement exactly the observed form, add positive/neighbor/boundary regressions, refresh ORACLE/SUBSET/inventory, rerun the bounded native schedule, and record the next site (or success). D-07 explicitly permits an observed site to be deferred with evidence if the chain exceeds the phase bound.

**Primary recommendation:** Treat `MOVE.W (d8,PC,Xn),(xxx).L` as the first (and currently only known) admission; build one exact-form CPU plan plus a bounded discovery loop, then close with all-title native receipts, a final first-fault ledger and the inventory/rights cascade.

## Observed First-Fault Discovery (2026-12-15)

All runs used the HEAD-built isolated native qualifier with the prepared relative schedules, bounded by `timeout`, writing only disposable output outside Git. No foreground frontend was launched.

| Title | Receipt status | start_observed | Active frames completed | First unsupported event | Board counters |
|-------|----------------|----------------|-------------------------|-------------------------|----------------|
| Last Resort | `active_frames_completed` | true | 3600 / 3600 | none | not emitted on success |
| Neo Bomberman | `active_frames_completed` | true | 3600 / 3600 | none | not emitted on success |
| The Last Blade | `unsupported_guest_event` | false | 0 / 3600 | PC `0x2D1E`, opcode `0x33FB`, component `main_cpu`, stage `execute`, reason `internal_failure`, device cause `owned_cpu`, underlying `owned_cpu_unsupported_opcode`, emulated cycle 57,422,936, 6,810,709 completed main instructions | unmapped writes 0, watchdog pets 1,146,417, watchdog resets 0 |

**Last Resort / Neo Bomberman:** no CPU or board gap is observable in the prepared windows. Their existing admitted forms (including the Phase 12 `CMP.W/L An,Dn` and Phase 13 `ORI.L`/`OR.W (d8,PC,Xn)` admissions) already cover the route. They remain the positive controls for the phase.

**The Last Blade:** one CPU gap observed. The fault is in cartridge fixed-window code (`PC < 0x100000`), not the shared BIOS boot path that already works for the other two titles. [VERIFIED: PC `0x2D1E` from the native receipt; `src/mvs/mvs_protocol.c:19` classifies `pc <= UINT32_C(0x0fffff)` as `GN_MVS_PC_CART_FIXED`] Because `start_observed` is false, the bounded active window cannot start until the boot/attract path stops faulting. The board has not yet shown a gap: the fault is CPU-only and the board counters are clean to the fault point.

### Decode of opcode `0x33FB`

`0x33FB` = binary `0011 0011 1111 1011`:

- bits 15-12 `0011` → MOVE, size bits 13-12 `11` → word
- bits 11-9 `001`, bits 8-6 `111` → destination EA mode 7 / register 1 → absolute long
- bits 5-3 `111`, bits 2-0 `011` → source EA mode 7 / register 3 → PC with brief index

Result: `MOVE.W (d8,PC,Xn),(xxx).L`. [VERIFIED: opcode `0x33FB` from the native receipt; EA field layout from experiments/owned_cpu/cpu.c:1001-1003; mode 7 register 3 = brief PC index and mode 7 register 1 = absolute long per experiments/owned_cpu/SUBSET.md:204,268]

Why the owned core rejects it: the memory-to-memory MOVE predicate requires both endpoints to satisfy `is_data_alterable_memory_ea`, and that predicate excludes mode 7 registers 2-4:

```c
/* experiments/owned_cpu/cpu.c:361-370 */
/* MC68000 data-alterable memory modes are (An), (An)+, -(An), d16(An),
 * brief d8(An,Xn), absolute short, and absolute long. This resolver keeps
 * address-register changes deferred so operations can commit them at the
 * correct predecrement/postincrement access boundary. */
static int is_data_alterable_memory_ea(uint16_t opcode) {
    const unsigned mode = (unsigned)((opcode >> 3) & 7u);
    const unsigned reg = (unsigned)(opcode & 7u);
    return mode >= 2u &&
        (mode < 7u || (mode == 7u && reg <= 1u));
}
```

```c
/* experiments/owned_cpu/cpu.c:998-1011 */
    const uint16_t operation = (uint16_t)(opcode & UINT16_C(0xf000));
    if (operation != UINT16_C(0x1000) &&
        operation != UINT16_C(0x3000)) return 0u;
    const uint16_t source_ea = (uint16_t)(opcode & UINT16_C(0x003f));
    const uint16_t destination_ea = (uint16_t)(
        (((opcode >> 6) & 7u) << 3) | ((opcode >> 9) & 7u));
    if (is_data_alterable_memory_ea(source_ea) == 0 ||
        is_data_alterable_memory_ea(destination_ea) == 0)
        return 0u;
```

The destination (`mode 7, reg 1`) is data-alterable; only the PC-indexed source is outside the family.

### Reusable implementation seam

The source resolver already handles PC displacement and brief PC index, with the extension-word address as the PC base and the MC68000 brief-extension guard:

```c
/* experiments/owned_cpu/cpu.c:918-941 */
    memset(ea, 0, sizeof(*ea));
    const uint32_t extension_address = *cursor;
    uint16_t extension = 0u;
    owned_cpu_status status = fetch_word(cpu, cursor, &extension);
    if (status != OWNED_CPU_OK) return status;
    if (reg == 2u) {
        ea->address = extension_address + sign_extend_word(extension);
        ea->address_cycles = width == 4u ? UINT64_C(12) : UINT64_C(8);
        return OWNED_CPU_OK;
    }

    /* Only the MC68000 brief index extension is in this owned subset. */
    if ((extension & UINT16_C(0x0700)) != 0u)
        return OWNED_CPU_UNSUPPORTED_OPCODE;
    const unsigned index_register = (unsigned)((extension >> 12) & 7u);
    uint32_t index = (extension & UINT16_C(0x8000)) != 0u
        ? cpu->address_registers[index_register]
        : cpu->data_registers[index_register];
    if ((extension & UINT16_C(0x0800)) == 0u)
        index = sign_extend_word((uint16_t)index);
    ea->address = extension_address + index +
                  sign_extend_byte((uint8_t)extension);
    ea->address_cycles = width == 4u ? UINT64_C(14) : UINT64_C(10);
    return OWNED_CPU_OK;
```

The existing executor resolves and reads the source before destination extensions, which is the sequence the ORACLE row for memory-to-memory MOVE already pins:

```c
/* experiments/owned_cpu/cpu.c:1671-1678 */
    data_alterable_memory_ea source;
    data_alterable_memory_ea destination;
    owned_cpu_status status = preflight_event(
        cpu, STEP_INSTRUCTION, instruction_cycles, 1u, 0u);
    if (status != OWNED_CPU_OK) return status;

    status = resolve_data_alterable_memory_ea(cpu, source_ea, cursor, width,
                                               &source);
```

**Timing derivation:** ORACLE row 537 records the Table 8-2 source-brief-index row as `18/18/18/22/24/22/26` in destination order `(An)/(An)+/-(An)/d16/index/abs.W/abs.L`. A brief PC-indexed source has the same EA cost as a brief An-indexed source (10 clocks for word), so `MOVE.W (d8,PC,Xn),(xxx).L` is 26 clocks, 5 word reads (opcode, source extension, source operand, destination address high, destination address low) and 1 word write. This is a manual-table derivation, not a directly fetched row; mark it for confirmation when the ORACLE row is written. [ASSUMED: timing derivation]

## Recommended Plan Shape

Four plans is a natural shape, with the discovery loop isolated so its unknown length cannot distort the acceptance plan.

1. **Plan 14-01 — First observed form and coverage harness.** Admit `MOVE.W (d8,PC,Xn),(xxx).L` exactly (predicate + executor + source resolver reuse), add positive/neighbor/boundary tests and named CTests, add the SUBSET/ORACLE rows, refresh the state inventory then the source manifest, and rerun the bounded The Last Blade schedule to record the next first-fault site (or success) in a path-free `build/phase14/` ledger. Re-run the existing `MOVEA.W`/`SUBA.L` controls unchanged.
2. **Plan 14-02 — Bounded iterative discovery loop.** For each newly observed first-fault site: decode the opcode, admit only that exact form, add the same three test classes, refresh the inventory, rerun the bounded schedule, and append the site with `fixed_here`/deferred disposition. Declare a round cap and a per-run time bound; if the cap is reached, stop and preserve every deferred site with evidence (D-07). Split into additional waves only if the planner needs more granular checkpoints.
3. **Plan 14-03 — Final all-title coverage receipts.** Run the prepared Last Resort and Neo Bomberman schedules and The Last Blade boot/attract/start plus its fixed active-frame window. Record status, `start_observed`, completed frames, board counters and any fault per title; optionally add a `replay_route.py` `schedule-end` receipt for the same schedule. Finalize the first-fault ledger with fixed/deferred dispositions.
4. **Plan 14-04 — Regression, inventory and rights cascade.** Run the owned-CPU and MVS CTest suites, refresh/check the inventory identities, rebind the fixture manifest (including its self-row) and then `docs/rights-inventory.md`, run the rights gates, remove disposable outputs, and leave the phase verification inputs.

The first plan must not assume the remaining fault chain length; the second plan is the only place that repeats discovery, and its cap is the mechanism that keeps the phase bounded.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Decode and execute newly observed MC68000 forms | Owned CPU core (`experiments/owned_cpu/cpu.c`) | — | The CPU owns opcode decode, EA resolution, flags, cycle accounting and the fail-closed fault. |
| Fault reporting and first-fault context | Owned CPU core + MVS instance layer (`src/instance.c`) | — | `owned_cpu` reports `fault_pc`/`instruction_register`; the instance maps them to component/stage/reason. |
| MVS board register behavior | MVS board layer (`src/mvs/mvs_bus.c`, `src/instance.c`) | — | P1/P2 control, status, sound command, watchdog and system latch are board-owned; no CPU change should absorb them. |
| Bounded native execution and receipts | Native qualifier (`tools/mvs/mvs_qualify.c`) | — | Owns active-frame schedules, frame inputs, scripted start and JSON fault reporting. |
| Deterministic replay | `tools/mvs/replay_route.py` against the libretro core | Native qualifier | Frontend-free schedule replay with content/core/schedule digests and a `fault_line`. |
| Test and inventory gates | CTest + `tools/owned_cpu/inventory.py` | — | Unit semantics, named CTests, source manifest and state inventory are the owned-CPU contract. |
| Rights/provenance rebinding | `tools/public_content.py`, `tools/verify_playable.py`, `docs/rights-inventory.md`, `tests/fixture/rights-manifest.json` | — | Any tracked ORACLE/CMakeLists change must rebind the committed source identities. |

## Standard Stack

This phase adds no third-party packages. It reuses the existing owned-CPU experiment and native qualification stack.

### Core
| Library / tool | Version | Purpose | Why Standard |
|----------------|---------|---------|--------------|
| C17 + target-based CMake | CMake 4.4.3, Apple clang 21.0.0 | Build the owned CPU experiment and runtime | Existing project contract; C17 is the accepted backend. |
| CTest | 4.4.3 | Named semantic/timing/safety tests | The owned-CPU suite is already 51 CTests. |
| Unity | pinned in `third_party/unity` | C unit assertions | Existing test dependency; no new framework. |
| Python 3 | 3.15.2 | Tooling, inventory, rights gates, receipts | Existing tooling language. |
| `mvs_qualify` | HEAD-built native target | Bounded guest execution and first-fault JSON | Existing native qualification path (D-01, D-05). |
| `replay_route.py` | in-tree | Frontend-free deterministic schedule replay | Existing replay path (D-05). |

### Supporting
| Library / tool | Version | Purpose | When to Use |
|----------------|---------|---------|-------------|
| `tools/owned_cpu/inventory.py` | in-tree | Refresh/check source manifest and state inventory | After every `cpu.c`/`cpu.h`/test/CMakeLists change. |
| `tools/public_content.py` | in-tree | Repository rights inventory validation | After any tracked ORACLE/CMakeLists change. |
| `tools/verify_playable.py` | in-tree | Fixture source identity and rights revision checks | Same boundary as the rights inventory. |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Extending the owned memory-to-memory MOVE family with the exact PC-indexed source | A general "all MOVE source EAs to all destinations" family | Rejected by D-02: speculative family completion is unbounded and not evidence-backed. |
| Native `mvs_qualify` receipts | A new dedicated coverage harness | Rejected by D-07/decisions: duplicates the established evidence path. |
| Exact-form admission | Importing a full 68000 core | Rejected by project rules: C17 owned subset, no broad dependency. |

**Installation:** none.

**Version verification:** no package installation; versions above are the local toolchain probed on 2026-12-15.

## Package Legitimacy Audit

No external packages are installed by this phase. No `[SLOP]`/`[SUS]` entries; no planner checkpoint is required for package installation.

## Architecture Patterns

### System Architecture Diagram

```
Phase 11 admitted bundle (private, generic v3)
        │
        ▼
mvs_qualify (native)  ──►  owned CPU execute_one  ──►  unsupported opcode?
        │                        │                        │
        │                        │ yes                    │ no
        │                        ▼                        ▼
        │              first-fault JSON            board + frame progression
        │              (pc, opcode, component,            │
        │               stage, reason, cycle)             │
        │                                                 ▼
        └──────────────► bounded active-frame receipt (status/start/frames)
                                 │
                                 ▼
                     first-fault ledger + coverage receipt
                     (ignored, path-free, build/phase14/)
                                 │
                                 ▼
             implement exact form + positive/neighbor/boundary tests
                                 │
                                 ▼
             ORACLE/SUBSET + inventory refresh + rights rebind
                                 │
                                 ▼
                    rerun bounded schedule (next fault or success)
```

### Recommended Project Structure (files this phase touches)

```
experiments/owned_cpu/
├── cpu.c                  # exact-form decode/execute + fault context
├── cpu.h                  # state-core identity (rewritten by refresh-state-inventory)
├── CMakeLists.txt         # named CTests for new positive/neighbor/boundary tests
├── SUBSET.md              # admitted-form row
├── source-manifest.json   # refreshed compiled-source hashes
└── state-inventory.json   # refreshed core identity/state inventory

tests/owned_cpu/
├── test_semantics.c       # positive/neighbor/boundary tests + --test dispatch + RUN_TEST
└── ORACLE.md              # timing/flag/access-count row and regression names

build/phase14/             # ignored private receipts, ledger, failed attempts
```

### Pattern 1: Fault-driven exact-form admission

**What:** Observe one first fault, decode the opcode from PC/opcode context, admit only that exact form (and its required EA resolver path), then add positive, neighbor and boundary regressions.

**When to use:** Every newly observed The Last Blade fault in this phase.

**Example (shape, not a patch):**

```c
/* Predicate: exact MOVE.W with brief PC-indexed source and absolute-long dest.
 * Keep every other source/destination pair closed. */
static int move_word_pc_indexed_to_absolute_long(uint16_t opcode) {
    if ((opcode & UINT16_C(0xf1ff)) != UINT16_C(0x31fb)) return 0;
    return 1;
}
```

The implementation should branch next to the existing memory-to-memory MOVE dispatch, preflight the 26-clock event, resolve the source with `resolve_memory_to_register_source_ea` (which admits PC brief index and rejects full-format extensions), read the source word, resolve the destination with `resolve_data_alterable_memory_ea`, write the destination word, and set the word MOVE flags. The exact mask/encoding and the destination EA decoding must be pinned by the test, not assumed.

### Pattern 2: Reuse the existing fault ledger shape

**What:** Record each observed site as `component`, `stage`, `reason`, `pc`, `opcode`, `active_frames`, `status`, `decoded_form`, `observed`, `fixed_here`, `fix`/`deferred_reason`.

**When to use:** Every native or replay receipt that faults.

The Neo Bomberman driver already contains a title-agnostic `parse_first_fault_line`/`record_replay_fault` pair whose docstring names the Phase 14 ledger:

```python
# tools/mvs/qualify_local_neobomberman.py:64-73
# The core's ``log_mvs_first_failure`` emits one bounded row per loaded instance:
#   glueyneo: MVS first fault: valid=.. component=.. stage=.. reason=..
#   site=.. cause=.. status=.. pc_valid=.. pc=%08x opcode_valid=.. opcode=%04x
#   bus_valid=.. bus_operation=.. bus_width=.. bus_address=%08x
# Only the marker and the fields needed for the Phase 14 ledger are parsed here;
# the numeric codes map to the same tokens ``native_failure`` uses.
```

The native qualifier's JSON already carries the same context under `native_failure` and `first_unsupported_event`, so the ledger can be built from either the native JSON or a `replay_route` receipt without inventing a new schema.

### Anti-Patterns to Avoid
- **Speculative family completion:** do not add adjacent sizes/EAs that no receipt has reached. D-02.
- **Aliasing a new form to an existing family by widening `is_data_alterable_memory_ea`:** that would silently admit PC-relative modes to every operation that uses the shared resolver. Add a dedicated exact-form path or a source resolver that is only used by this instruction.
- **Removing or relaxing an admitted row/neighbor to make a route pass:** D-03 explicitly forbids it.
- **Using the frontend for discovery:** D-05 makes native/replay evidence sufficient; a frontend claim would need a new host gate.
- **Committing private receipts or media:** D-06; keep them under ignored `build/phase14/`.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| PC-relative / brief-index EA resolution | A second PC-index implementation | `resolve_memory_to_register_source_ea` (`cpu.c:908-942`) | It already applies the extension-word PC base, signed d8, word/long index selection and the brief-format guard. |
| Data-alterable destination resolution | A one-off absolute-long resolver | `resolve_data_alterable_memory_ea` (`cpu.c:827-905`) | It owns the abs.L extension read and address-error contract. |
| Fault ledger parsing | A new ledger schema/parser | Existing `parse_first_fault_line`/`record_replay_fault` pattern | Keeps one ledger vocabulary and the same numeric-code mapping. |
| Source/state identity refresh | Manual hash edits | `inventory.py refresh-state-inventory` then `refresh-manifest` | The refresh order matters; the tool rewrites `cpu.h` and both JSON identities. |
| Rights rebinding | Hand-edited digests | The Phase 13 cascade commands (fixture rebind, then inventory rebind) | The gates check committed blob digests and ancestor revisions. |
| Deterministic replay | A new replay engine | `tools/mvs/replay_route.py` | It already binds core/content/schedule digests and reports `fault_line`. |

**Key insight:** Every reusable seam for this phase already exists; the work is one exact-form admission plus evidence and bookkeeping, repeated only as far as observed faults require.

## Common Pitfalls

### Pitfall 1: The fault is before the attract verdict, so "active frames completed" is zero
**What goes wrong:** A plan assumes The Last Blade's 3600-frame window can be measured immediately and treats `active_frames_completed: 0` as a scheduling bug.
**Why it happens:** `mvs_qualify` only starts the active schedule after `player_start_with_p1_indication`; a boot fault prevents that.
**How to avoid:** Sequence the phase as boot-fault discovery first, then the bounded active window. Record `start_observed: false` as the correct outcome for a pre-start fault.
**Warning signs:** Receipt `status: unsupported_guest_event` with `start_observed: false` and `active_frames_completed: 0`.

### Pitfall 2: PC-indexed source is not a data-alterable EA
**What goes wrong:** Widening the shared data-alterable predicate admits PC-relative modes to unrelated instructions.
**Why it happens:** The memory-to-memory MOVE family uses one predicate for both endpoints.
**How to avoid:** Add a dedicated exact-form predicate/executor, or use the read-only source resolver for this form only. Keep `is_data_alterable_memory_ea` unchanged.
**Warning signs:** Neighbor tests for other instructions start accepting `d16(PC)` or `d8(PC,Xn)`.

### Pitfall 3: Wrong read/write order and count
**What goes wrong:** The test expects a different callback sequence or cycle count than the manual-derived 26/5/1.
**Why it happens:** The source must be resolved/read before destination extensions; the abs.L destination adds two extension reads.
**How to avoid:** Pin the order in the positive test: opcode → source brief-index extension → source word → destination abs.L high → destination abs.L low → destination word write. Confirm the 26-clock derivation against UM Rev. 9.1 Table 8-2 when writing the ORACLE row.
**Warning signs:** Test passes with a different read count or a different odd-address behavior.

### Pitfall 4: Inventory refresh order
**What goes wrong:** `source-manifest.json` hashes stale `cpu.h` bytes.
**Why it happens:** `refresh-state-inventory` rewrites `OWNED_CPU_STATE_CORE_IDENTITY_SHA256` in `cpu.h` and the inventory; running `refresh-manifest` first leaves stale hashes.
**How to avoid:** Run `refresh-state-inventory` first, then `refresh-manifest`, then `owned_cpu_inventory`/`owned_cpu_inventory_check`.
**Warning signs:** `owned_cpu_inventory_check` fails on `cpu.h` or `source-manifest.json`.

### Pitfall 5: Rights cascade ordering and the self-row
**What goes wrong:** The rights gate fails after the ORACLE/CMakeLists change.
**Why it happens:** `tests/owned_cpu/ORACLE.md` and the root `CMakeLists.txt` rows are committed-identity-bound, and `tests/fixture/rights-manifest.json` has a self-row.
**How to avoid:** Rebind the fixture manifest first (including its self-row), commit, then rebind `docs/rights-inventory.md`; run `public_content.validate_repository_inventory()` and `verify_playable.fixture_source_identity_errors(..., "HEAD")`.
**Warning signs:** `rights-path-set`, stale digest, or non-ancestor revision errors.

### Pitfall 6: The isolated preset has one known unrelated failure
**What goes wrong:** A full `ctest --preset owned-debug-isolated` run reports `libretro_frontend_registration` and the phase treats it as a regression.
**Why it happens:** `tests/libretro/test_frontend_registration.py` hardcodes `BUILD_DIR = ROOT / "build/owned-debug"`.
**How to avoid:** Scope the phase gate to the owned-CPU and MVS suites, or exclude that test and record the known pre-existing limit. Do not "fix" it as part of this phase.
**Warning signs:** The only failure is the frontend registration test under the isolated preset.

## Code Examples

### Native bounded discovery command shape

```bash
# Bounded, private output outside Git. The bundle and schedule are the Phase 11/13
# admitted private files; substitute the relative path from 14-CONTEXT.md.
timeout 300 build/owned-debug-isolated/mvs_qualify <phase11-bundle> \
  --input-script coin@1,start@599 \
  --active-frames 3600 \
  --frame-inputs "1:0x1,2:0x1,...,599:0x2,...,900:0x60,..." \
  > /tmp/p14/<title>.json
```

Notes from the tool contract:
- `--active-frames` requires `--input-script`; the script format is `coin@<n>,start@<m>` with `n < m` and `m <= 1200`. [VERIFIED: tools/mvs/mvs_qualify.c:28-31, 482-507]
- `--frame-inputs` is a comma-separated `frame:0xmask` list, strictly increasing, frames `< active_frames`, at most 64 events, masks within `GN_MVS_INPUT_SUPPORTED_MASK`. [VERIFIED: tools/mvs/mvs_qualify.c:30, 1653-1690]
- `MAX_ACTIVE_FRAMES` is 3600, so the phase cannot extend a native active window beyond 3600 frames. [VERIFIED: tools/mvs/mvs_qualify.c:31]

### Fault receipt fields to record

```json
{
  "status": "unsupported_guest_event",
  "start_observed": false,
  "active_frames_requested": 3600,
  "active_frames_completed": 0,
  "first_unsupported_event": {
    "pc": 11550,
    "opcode": 13307,
    "mame_unmapped_write_count": 0,
    "mame_watchdog_pet_count": 1146417,
    "mame_watchdog_reset_count": 0
  },
  "native_failure": {
    "component": "main_cpu",
    "stage": "execute",
    "reason": "internal_failure",
    "underlying_status": "owned_cpu_unsupported_opcode",
    "emulated_cycle": 57422936,
    "completed_main_instructions": 6810709,
    "pc": 11550,
    "opcode": 13307
  }
}
```

The qualifier prints `first_unsupported_event` from `result->fault_pc`/`instruction_register` plus the board observation counters: [VERIFIED: tools/mvs/mvs_qualify.c:604-613]

```c
        printf(",\"first_unsupported_event\":{\"pc\":%u,\"opcode\":%u,"
               "\"mame_unmapped_write_count\":%u,"
               "\"mame_watchdog_pet_count\":%u,"
               "\"mame_watchdog_reset_count\":%u}",
               result->fault_pc, (unsigned)result->instruction_register,
               observation.mame_unmapped_write_count,
               observation.mame_watchdog_pet_count,
               observation.mame_watchdog_reset_count);
```

### Test pattern (positive / neighbor / boundary)

Follow the existing `owned_cpu_suba_*` and `or_word_pc_indexed_*` pattern:
- **Positive:** all index register classes (Dn/An, word/long), signed d8, PC base = extension-word address, values/flags, exact cycles, exact ordered reads/writes, no register writes.
- **Neighbor:** PC displacement source, absolute-short destination, other sizes, An-direct/immediate endpoints and full-format index stay `OWNED_CPU_UNSUPPORTED_OPCODE` with no side effects.
- **Boundary:** odd source EA enters vector 3 before the operand read; odd destination enters vector 3 after the source read and before the write; extension-fetch failure is terminal; counter overflow preflight is atomic.

Register the new tests with a `RUN_TEST` line in the full-suite block and an `else if (strcmp(argv[2], ...))` branch in `main` (`tests/owned_cpu/test_semantics.c`), then add named CTests in `experiments/owned_cpu/CMakeLists.txt` following the existing 51-test pattern. [VERIFIED: experiments/owned_cpu/CMakeLists.txt:125-355]

### Inventory and rights gates

```bash
python3 tools/owned_cpu/inventory.py refresh-state-inventory
python3 tools/owned_cpu/inventory.py refresh-manifest
ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_inventory' --output-on-failure --no-tests=error
python3 -I -c 'import sys; sys.path.insert(0,"tools"); import public_content; r=public_content.validate_repository_inventory(); assert r["passed"] is True; print("rights inventory ok", r["items"])'
python3 -I -c 'import sys; sys.path.insert(0,"tools"); from pathlib import Path; import verify_playable as v; e=v.fixture_source_identity_errors(Path("."), Path("."), "HEAD"); assert not e, e; print("fixture identities ok")'
```

The refresh order is load-bearing: `refresh-state-inventory` rewrites the identity macro in `cpu.h` and both inventory identities, then `refresh-manifest` hashes the final bytes. [VERIFIED: tools/owned_cpu/inventory.py:603-627; CITED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-01-SUMMARY.md:146-147]

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Admit broad instruction families speculatively | Fault-driven exact-form admission with positive/neighbor/boundary tests | Established across Phases 05-13 | Keeps the owned subset bounded and every row evidence-backed. |
| Frontend-only route evidence | Native `mvs_qualify` + frontend-free `replay_route` | Phases 12-13 | Coverage can be proved without a host session (D-05). |
| Manual ledger prose | Path-free first-fault ledger with component/stage/reason/PC/opcode | Phase 13 | The Phase 14 ledger extends the same schema. |

**Deprecated/outdated:**
- Treating `MOVEA.W`/`SUBA.L` as new work: they are already admitted rows with tests and are regression controls only (D-03). [VERIFIED: experiments/owned_cpu/SUBSET.md:260-271; tests/owned_cpu/ORACLE.md:574-578,589]
- Assuming the Phase 13 `first-fault-ledger.json` already covers The Last Blade: it records only the two Neo Bomberman sites. [VERIFIED: build/phase13/first-fault-ledger.json]

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `MOVE.W (d8,PC,Xn),(xxx).L` is the only boot-blocking fault at PC `0x2D1E`; further distinct faults may follow. | Observed Discovery | The discovery loop may need more rounds than planned; D-07 permits deferral with evidence. |
| A2 | The form costs 26 clocks with 5 word reads and 1 word write. | Observed Discovery / Code Examples | A wrong ORACLE row would be a baseline error; confirm against UM Rev. 9.1 Table 8-2 when writing it. |
| A3 | The prepared coin/start/movement schedule will reach the attract/start verdict once boot faults are resolved. | Recommended plan shape | If not, the plan must adjust the schedule offline and regenerate the replay (Claude's Discretion). |
| A4 | No board change is required for the observed window; the board counters are clean only to the fault point. | Observed Discovery | A later receipt could expose a board fault; the ledger must record it as `component: board` and the plan must implement or defer it. |
| A5 | The three Phase 11 generic v3 bundles remain present and unchanged. | Environment Availability | If a bundle changed, the receipt identity would need re-admission; do not silently substitute media. |

## Open Questions

> **Resolved by plan:** 14-01 admits the first exact form, 14-02 runs the bounded discovery loop with declared form/run caps and records every site as fixed or deferred, and 14-03 records the all-title observed outcome. The items below are answered procedurally by those plans; no further pre-plan research is required.

1. **How many further The Last Blade first-fault sites remain?**
   - What we know: one boot-path CPU fault is decoded; the fault occurs before the attract verdict.
   - What's unclear: the remaining boot/attract/start chain.
   - Recommendation: bounded iterative discovery with a declared round cap; each round implements exactly the observed form, reruns, and records the next site. Defer the remainder with evidence if the cap is reached.
   - **Resolved by plan:** 14-02 declares a four-form/eight-run/300-second cap; sites beyond it are deferred with `deferred_reason` and a receipt digest (D-07).

2. **Does The Last Blade reach the attract/start and the 3600-frame active window after the boot faults are fixed?**
   - What we know: the shared BIOS boot path works for Last Resort and Neo Bomberman; The Last Blade's fault is in cart fixed-window code.
   - What's unclear: whether the game's own boot reaches the BIOS attract handoff within the bounded run.
   - Recommendation: record the observed outcome; if start is not reached, the bounded window is boot/attract coverage and the plan states that explicitly (D-04).
   - **Resolved by plan:** 14-03 records the observed status/`start_observed`/completed frames as bounded coverage evidence; a pre-start fault is a valid result under D-04, not a failed playable claim.

3. **Should the new form be admitted as an exact pair or a broader `MOVE.W` source family?**
   - What we know: D-02 requires the exact observed form; the neighbor controls must stay closed.
   - What's unclear: whether the next fault needs an adjacent PC-relative source/destination pair.
   - Recommendation: exact pair now; add adjacent pairs only when a receipt reaches them.
   - **Resolved by plan:** 14-01 admits the exact `0x33FB` pair only; 14-02 adds another exact form only when a new receipt reaches it.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|-------------|-----------|---------|----------|
| CMake | Build/CTest | ✓ | 4.4.3 | — |
| CTest | Test gate | ✓ | 4.4.3 | — |
| Python 3 | Tooling/receipts | ✓ | 3.15.2 | — |
| Apple clang | C17 build | ✓ | 21.0.0 | — |
| `mvs_qualify` (isolated build) | Native discovery | ✓ | HEAD-built target | Rebuild with the isolated preset |
| `glueyneo_libretro.dylib` (isolated build) | `replay_route.py` | ✓ (present; rebuild from HEAD before use) | — | Native receipts are sufficient if replay is deferred |
| Phase 11 admitted bundles | All three titles | ✓ (present) | — | None; these are the admitted private inputs |
| RetroArch | Foreground route | not required | — | D-05 excludes foreground work |

**Missing dependencies with no fallback:** none for the native/replay path.

**Missing dependencies with fallback:** a current HEAD-built libretro dylib for `replay_route`; rebuild it or use native receipts.

## Validation Architecture

> `workflow.nyquist_validation` is `true` in `.planning/config.json`, so this section is included.

### Test Framework
| Property | Value |
|----------|-------|
| Framework | Unity (C) + CTest; Python `unittest` for tooling |
| Config file | `experiments/owned_cpu/CMakeLists.txt`, root `CMakeLists.txt`, `CMakePresets.json` |
| Quick run command | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_' --output-on-failure --no-tests=error` |
| Full suite command | `ctest --preset owned-debug-isolated` (exclude `^libretro_frontend_registration$` and record the known pre-existing isolated-preset limit) |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| CPU-01 | New The Last Blade form decodes/executes with correct values, flags, timing and access counts | unit | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_<new_test>$'` | ❌ Wave 0 |
| CPU-01 | Neighboring source/destination forms stay fail-closed | unit | same, neighbor CTest | ❌ Wave 0 |
| CPU-01 | Odd EA, extension-fault and counter-overflow boundaries are atomic | unit | same, boundary CTest | ❌ Wave 0 |
| CPU-01 | Last Resort and Neo Bomberman complete 3600 active frames with no fault | native receipt (private) | `mvs_qualify ... --active-frames 3600` + JSON status check | ✅ (manual/private; no CTest) |
| CPU-01 | The Last Blade boot/attract/start window has no unsupported fault, or each site is deferred with evidence | native receipt + ledger | `mvs_qualify ...` + ledger check | ❌ Wave 0 (ledger under `build/phase14/`) |
| CPU-01 | `MOVEA.W`/`SUBA.L` rows and tests remain valid regression controls | unit | `ctest ... -R '^owned_cpu_(semantics|suba_)'` | ✅ |
| CPU-01 | Source/state identity and rights cascade are current | tooling | `owned_cpu_inventory`, `owned_cpu_inventory_check`, `public_content.validate_repository_inventory()`, `verify_playable.fixture_source_identity_errors(..., "HEAD")` | ✅ |

### Sampling Rate
- **Per task commit:** focused owned-CPU CTests for the changed form (`-R '^owned_cpu_'`).
- **Per wave merge:** the full owned-CPU suite plus `mvs_qualify`/`replay_route`-related MVS CTests.
- **Phase gate:** full suite green (with the known isolated-preset exclusion recorded), every observed first-fault site resolved or deferred, ledger and rights/inventory gates passing.

### Wave 0 Gaps
- [ ] New positive/neighbor/boundary test functions in `tests/owned_cpu/test_semantics.c`.
- [ ] Named CTests in `experiments/owned_cpu/CMakeLists.txt` for each new test.
- [ ] `build/phase14/` private ledger and receipt directory (`umask 077`), path-free.
- [ ] A bounded The Last Blade schedule (script + `--frame-inputs` event list) with a unit test if a small driver is added.
- [ ] `tests/owned_cpu/ORACLE.md` and `experiments/owned_cpu/SUBSET.md` rows for each admitted form.

## Security Domain

> `security_enforcement` is enabled with ASVS level 1.

### Applicable ASVS Categories
| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | No auth surface. |
| V3 Session Management | no | No session surface. |
| V4 Access Control | no | No access-control surface. |
| V5 Input Validation | yes | Exact opcode masks, brief-extension guards, EA/address validation, fail-closed unsupported status. |
| V6 Cryptography | no | No cryptography. |

### Known Threat Patterns for the owned CPU / MVS stack
| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Out-of-bounds EA read/write from a malformed opcode/extension | Tampering | Exact masks, `resolve_*` bounds, address-error vector 3, negative tests. |
| Integer overflow in cycle/counter accounting | Tampering | `preflight_event`/counter preflight before side effects; overflow returns a distinct status. |
| Fail-open decode (an unadmitted form silently executing) | Elevation of privilege | Neighbor tests assert `OWNED_CPU_UNSUPPORTED_OPCODE` with no side effects. |
| Extension-fetch fault leaving partial architectural state | Tampering | Tests pin extension-before-preflight atomicity and terminal host faults. |
| Memory-safety defect in new C code | Tampering | ASan/UBSan preset (`ADDRESS_UNDEFINED`) and the owned-CPU safety CTests. |

## Sources

### Primary (HIGH confidence)
- `experiments/owned_cpu/cpu.c:355-370, 918-942, 987-1011, 1660-1683` — data-alterable predicate, PC-index resolver, memory-to-memory MOVE predicate/executor.
- `experiments/owned_cpu/CMakeLists.txt` — 51 named CTests and test registration pattern.
- `experiments/owned_cpu/SUBSET.md` — admitted forms, including the recorded `MOVEA.W`/`SUBA.L` rows.
- `tests/owned_cpu/ORACLE.md:537, 574-578, 589` — Table 8-2/8-4 rows and regression names.
- `tools/mvs/mvs_qualify.c:24-33, 482-507, 598-613, 1400-1414, 1653-1690` — native schedule/script limits and fault JSON.
- `tools/mvs/qualify_local_neobomberman.py:64-160` — title-agnostic first-fault ledger parser.
- `tools/owned_cpu/inventory.py:603-627` — refresh/check commands and ordering.
- `include/glueyneo/glueyneo.h:30-63` — profile and input-mask constants.
- `src/instance.c:805-835, 1238-1245, 1678-1690` — MVS board register addresses and watchdog handling.
- `src/mvs/mvs_protocol.c:16-23, 64-107, 161-217` — PC-region classification and attract/start verdict.

### Secondary (MEDIUM confidence)
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-CONTEXT.md` — locked decisions and canonical references.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md:77` — Phase 14 success criterion.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/13-neo-bomberman-playable-route/13-01-PLAN.md`, `13-03-PLAN.md`, `13-03-SUMMARY.md` — exact-form admission and rights-cascade pattern.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` — known isolated-preset `libretro_frontend_registration` limit.
- `build/phase13/first-fault-ledger.json` — prior two-site ledger shape.
- `build/phase13/native-route-summary.json` — the prior 3600-frame control receipt and owned-CPU CTest list.
- `build/phase11/generic-sets-receipt.json` — all three Phase 11 bundles admitted under the generic v3 profile.

### Tertiary (LOW confidence)
- The 26-clock/5-read/1-write timing for `MOVE.W (d8,PC,Xn),(xxx).L` is derived from the Table 8-2 brief-index row recorded in ORACLE row 537; confirm directly against UM Rev. 9.1 Table 8-2 when writing the ORACLE row.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — no new packages; toolchain and test framework are existing and probed.
- Architecture: HIGH — the fault path, extension seam and ledger/rights patterns are read from source.
- Pitfalls: HIGH for the mechanical pitfalls; MEDIUM for the remaining The Last Blade fault-chain size.

**Research date:** 2026-12-15
**Valid until:** 2026-01-14 for the mechanical seams; re-run native discovery if the owned CPU or qualifier changes.
