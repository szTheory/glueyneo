# Phase 05: Selected MVS Boot - Pattern Map

**Mapped:** 2026-10-16
**Files analyzed:** 13 likely implementation/test files
**Analogs found:** 13 / 13 files; the MVS game-rendering behavior itself has no implementation analog

The historical selected-game bus-fault cause remains unknown; CPU and board
changes are conditional on a new first event. Named analogs are tracked source.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `src/sdk_private.h` | model | event-driven | `src/instance.c` failure record | role-match |
| `src/instance.c` | service | request-response | same per-instance MVS fault/failure path | exact |
| `src/mvs/mvs_bus.c` | service | request-response | sound bus failure record/callback | exact |
| `tools/mvs/mvs_qualify.c` | controller | request-response | existing native MVS runner/report | exact |
| `tools/mvs/qualify_local_boot.py` | utility | batch | existing private runner wrapper and sanitizer | exact |
| `tests/mvs/qualification_failure_driver.c` | test | request-response | synthetic MVS fault driver | exact |
| `tests/mvs/test_mvs_qualification.py` | test | batch | synthetic importer/runner integration tests | exact |
| `experiments/owned_cpu/cpu.c` | model | request-response | existing narrow MC68000 instruction cases | exact, if implicated |
| `tests/owned_cpu/test_semantics.c` | test | request-response | focused instruction side-effect tests | exact, if CPU changes |
| `tests/mvs/test_mvs.c` | test | event-driven | board and libretro callback contract checks | exact |
| `src/libretro/libretro_core.c` | component | event-driven | existing GNFX frame and MVS callback branches | partial for MVS pixels |
| `tests/libretro/retroarch_smoke.py` | utility | batch | bounded frontend input/result validator | exact |
| `tests/libretro/test_retroarch_smoke.py` | test | batch | mocked app/content validation tests | exact |

## Pattern Assignments

### First-event state, native report, and Python wrapper

**Analogs:** `src/sdk_private.h` (55-92), `src/instance.c` (162-178, 250-273,
318-327), `src/mvs/mvs_bus.c` (206-219, 241-328),
`tools/mvs/mvs_qualify.c` (164-193, 349-365),
`tools/mvs/qualify_local_boot.py` (508-531, 534-599, 640-655).

The per-image record is first-wins. Main bus details are separate; sound keeps
stage, reason, and status. Join both at the existing runner report, preserving
unknowns and using a stable path-free site token. The private tuple is currently
only component/stage/reason:

~~~c
if (failure == NULL || failure->valid != 0u ||
    component == GN_MVS_FAILURE_COMPONENT_NONE ||
    stage == GN_MVS_FAILURE_STAGE_NONE ||
    reason == GN_MVS_FAILURE_REASON_NONE) return;
failure->component = component;
failure->stage = stage;
failure->reason = reason;
failure->valid = 1u;
~~~

Main-bus capture is guarded by `mvs_bus_fault_valid == 0u`. Extend its
address/access/width report and the generic failure formatter together.
Python's `safe_native_failure` / `safe_result` enforce a finite schema;
extend their allow-list and bounds instead of forwarding arbitrary JSON.

### Synthetic first-event coverage

**Analogs:** `tests/mvs/qualification_failure_driver.c` (107-160) and
`tests/mvs/test_mvs_qualification.py` (1604-1702); CTest registers the
existing `mvs_failure_diagnostics` target in `CMakeLists.txt` (608-611).

The driver selects named test-hook faults and calls the qualification execution
function on a synthetic instance. Python builds a synthetic bundle, invokes the
driver and checks sanitized JSON. Extend this seam for event detail/order,
missing fields, reset/isolation, and formatter preservation; current assertions
cover only coarse classification.

~~~python
execution = subprocess.run([self.failure_driver, output_path, case],
                           capture_output=True, text=True, check=False)
safe = safe_result(json.loads(execution.stdout))
~~~

### Diagnosed CPU or board behavior

**CPU analogs:** `experiments/owned_cpu/cpu.c` (1130-1168),
`experiments/owned_cpu/SUBSET.md` (supported-family table), and
`tests/owned_cpu/test_semantics.c` (430-486).

Do not select an instruction family until the first captured PC/opcode/access
supports it. Existing implementation cases guard the exact encoding/mode,
fetch extension words with error handling, check alignment before bus effects,
then apply flags, ordered transfers and timing. Tests assert cycles, reads and
writes, register preservation, flags, and odd-address behavior. Record admitted
neighbors and unsupported forms in SUBSET.md; keep them fail-closed.

~~~c
} else if ((*opcode & UINT16_C(0xf1f8)) == UINT16_C(0x2148)) {
    /* Exact MOVE.L An,(d16,An) family; other destination modes stay unsupported. */
    uint16_t displacement = 0u;
    status = fetch_word(cpu, &cursor, &displacement);
    if (status != OWNED_CPU_OK) {
        cpu->fault_pc = instruction_pc;
        cpu->instruction_register = *opcode;
        return status;
    }
~~~

**Board analogs:** `src/instance.c` device/window handlers, `src/mvs/mvs_bus.c`
sound callbacks, and `tests/mvs/test_mvs.c` (3178-3195). The board test
aggregator runs dedicated input, IRQ, I/O, calendar, sound-command, and bus
boundary checks. Implement only the cited register/window/device behavior and
add its focused synthetic guest assertion; do not turn an unknown address into
a permissive sink.

### Video output and adapter callbacks

**Analogs:** `src/instance.c` (2404-2478) public GNFX frame contract and
`src/libretro/libretro_core.c` (249-312) consumer callback flow.

The native frame API validates format, geometry, pitch, and capacity, then
reports produced pixels; GNFX renders its guest-controlled marker. Libretro's
MVS branch runs the guest but explicitly clears the frame:

~~~c
/* Phase 06 owns rendering; never show stale GNFX pixels as MVS video. */
memset(pixels, 0, sizeof(pixels));
video_cb(pixels, GN_FRAME_WIDTH, GN_FRAME_HEIGHT, GN_FRAME_PITCH);
~~~

There is no MVS renderer to copy. Reuse GNFX only for buffer/callback
semantics. Replace the black-frame assertion in `tests/mvs/test_mvs.c`
(1702-1711) with guest-derived bounded title/attract evidence; Phase 06 retains
active-scene controls and scrolling.

### GNMV format validation and load/error lifecycle

**Format references:** `tools/mvs/mvs_import.c` (563-586) emits GNMV v2 and
seven regions when the selected audio BIOS is present. The adapter parser in
`src/libretro/libretro_core.c` (145-203) accepts the v2 shape and rejects the
six-region legacy form with “missing audio BIOS.”

The smoke validator and fixture currently encode version 1/six regions:
`tests/libretro/retroarch_smoke.py` (80-101) and
`tests/libretro/test_retroarch_smoke.py` (108-125). Update positive checks for
v2; retain v1 only as an explicit rejection/compatibility case. Keep the
existing unique-role, exact-size, bounds, and full-consumption checks.

For lifecycle, copy `retro_load_game`'s validate-before-create and
unload-on-load-failure flow (138-203), plus the rejected-load → valid-load →
unload/reload checks in `tests/mvs/test_mvs.c` (1730-1790). Keep errors
generic. Mocked smoke tests do not establish actual selected-media behavior.

## Shared Patterns

Keep first-event ownership per instance and preserve it through the C formatter,
synthetic driver, and Python sanitizer. Public errors use fixed messages and
finite tokens; private paths and media identities stay local. Runner exit or
BIOS handoff alone is not the boot result: acceptance needs guest progress and
visible attract/title output in actual pinned RetroArch.

## No Analog Found

| Behavior | Closest evidence | Gap |
|---|---|---|
| MVS game pixel generation | GNFX frame contract in `src/instance.c`; black MVS callback in `src/libretro/libretro_core.c` | No emulated MVS rendering path exists. |
| Stable source-site identifier in a first-event report | Existing PC/opcode and bus address/access/width fields | No path-free source-site token is defined; use a bounded stable identifier if diagnostics require it. |

## Verification Commands

After implementation, the focused synthetic MVS/import/frontend-contract group
is already registered:

~~~sh
cmake --build --preset owned-debug
ctest --preset owned-debug -R 'mvs_failure_diagnostics|mvs_import_contract|mvs_import_mutation|mvs_callback_contract|mvs_boot_checkpoint|mvs_attract_predicate|mvs_board_behavior|qualification_frontend_smoke' --output-on-failure
~~~

If the captured cause requires an owned CPU change, add:

~~~sh
ctest --preset owned-debug -R 'owned_cpu_semantics|owned_cpu_faults' --output-on-failure
~~~

`qualification_frontend_smoke` is synthetic/mocked coverage. The real
integration command uses the existing script with the pinned app, built core,
and ignored local normalized v2 bundle:

~~~sh
python3 tests/libretro/retroarch_smoke.py --retroarch <pinned-app> --core <built-core> --content <ignored-local-v2-bundle>
~~~

**Analog search scope:** tracked MVS runtime, CPU, runner/importer, and native/
libretro test sources. No retired phase plans or private-media outputs used.
