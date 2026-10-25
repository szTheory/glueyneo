# Phase 06: Active Title Control - Pattern Map

**Mapped:** 2026-10-20
**Files analyzed:** 9 planned implementation/test files, plus documentation and retained consumer references
**Analogs found:** 9 / 9

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `include/glueyneo/glueyneo.h` | model (public input contract) | request-response | same | exact |
| `src/instance.c` | model (MVS bus, scheduler, renderer) | event-driven / transform | same | exact |
| `src/libretro/libretro_core.c` | controller (frontend adapter) | request-response | same | exact |
| `tools/mvs/mvs_qualify.c` | utility (bounded native runner) | batch / file-I/O | same | exact |
| `tools/mvs/qualify_local_boot.py` | utility (local qualification orchestration) | batch / file-I/O | same | exact |
| `tests/mvs/test_mvs.c` | test (synthetic MVS guest and adapter) | event-driven | same | exact |
| `tests/mvs/test_mvs_qualification.py` | test (runner/report contract) | batch | same | exact |
| `tests/libretro/retroarch_smoke.py` | test (actual frontend automation) | event-driven | same | partial |
| `src/sdk_private.h` | utility (private renderer/observation interface; change only if a demonstrated seam needs it) | request-response | same | role-match |

The checked analog paths are git-tracked. `docs/mvs-media.md` is the current source-register and limitation document to update with evidence from this phase. `tests/libretro/callback_harness.c` is a retained consumer reference; its RIGHT/LEFT semantics belong to the public GNFX marker fixture and are not MVS controls. `src/mvs/mvs_bus.c` owns memory-backed ROM/RAM and sound-bus helpers, while the P1 IO register decode is in `src/instance.c`.

## Pattern Assignments

### `include/glueyneo/glueyneo.h` — public held-input contract

**Analog:** `include/glueyneo/glueyneo.h` lines 31-34, 249-252.

The current ABI gives Coin1 and P1 Start distinct public bits and documents that the whole mask is per-instance held state, cleared on successful MVS load or reset. Extend this contract additively: preserve those values, reject unsupported bits, document each added hardware line, and avoid exposing RetroPad IDs or game-specific action names.

```c
#define GN_MVS_INPUT_COIN1 UINT32_C(0x00000001)
#define GN_MVS_INPUT_P1_START UINT32_C(0x00000002)
#define GN_MVS_INPUT_SUPPORTED_MASK \
    (GN_MVS_INPUT_COIN1 | GN_MVS_INPUT_P1_START)
/* MVS inputs belong to one instance, remain held until changed and clear on
 * successful MVS load or gn_reset. Bits follow the cited active-low status
 * registers. A diagnostic-profile image does not accept MVS inputs. */
GN_API gn_status gn_set_mvs_inputs(gn_instance *instance, uint32_t input_mask);
```

### `src/instance.c` — control bus, cycle accounting, and shared snapshot renderer

**Analog:** `src/instance.c` lines 969-1010, 2358-2370, 2502-2532, 2749, and 3319-3432.

The native setter validates before changing state, checks that an MVS image is loaded, records an input edge for the existing protocol observer, then stores the complete mask in the instance image:

```c
if ((input_mask & ~GN_MVS_INPUT_SUPPORTED_MASK) != 0u)
    return GN_STATUS_INVALID_ARGUMENT;
if (instance == NULL) return GN_STATUS_INVALID_ARGUMENT;
if (instance->image == NULL) return GN_STATUS_INVALID_STATE;
gn_image *image = instance->image;
if (image->mvs_region_count == 0u) return GN_STATUS_UNSUPPORTED_PROFILE;
if (image->mvs_inputs != input_mask) {
    gn_mvs_protocol_note_input_change(&image->mvs_protocol,
                                       image->mvs_inputs, input_mask);
    image->mvs_inputs = input_mask;
}
```

P1 word reads are decoded in the machine bus callback. Today their high control byte is idle and the low byte carries DIP switches. Preserve that split, the existing address mirrors and supported widths; apply active-low P1 lines in the high byte without disturbing unrelated bits. Coin and Start already demonstrate active-low state composition in `gn_mvs_status_a_value` and `gn_mvs_status_b_value` (lines 612-627). The `gn_mvs_bus_read*` helpers in `src/mvs/mvs_bus.c` are for owned memory regions and sound transfers, not this IO decode.

```c
if (gn_mvs_p1_control_decode(address)) {
    *value = (uint16_t)(((uint16_t)GN_MVS_REG_P1_CONTROL_IDLE << 8) |
                        GN_MVS_REG_DIPSW_DEFAULT);
    return 1;
}
```

The scheduler advances raster state from executed CPU clocks, crossing each VBlank and auto-animation boundary in order. `gn_run_mvs` calls it with `step.elapsed_cycles`; retain that executed-time accounting and instruction overshoot reporting when reconciling frame boundaries. Do not substitute host elapsed time or discard overshoot.

```c
const uint64_t to_event = to_vblank < to_animation
    ? to_vblank : to_animation;
if (remaining < to_event) {
    position = (position + remaining) % GN_MVS_FRAME_CYCLES;
    break;
}
remaining -= to_event;
position = (position + to_event) % GN_MVS_FRAME_CYCLES;
if (to_event == to_vblank) {
    image->mvs_irq_pending_mask |= GN_MVS_IRQ_BIT_VBLANK;
    if (image->mvs_frame_count != UINT32_MAX) ++image->mvs_frame_count;
}
if (to_event == to_animation) gn_mvs_video_animation_tick(image);
```

The private renderer is a pure observation into caller-owned XRGB storage. It validates exact dimensions, pitch, checked capacity, region sizes and sprite zoom before drawing. Per scanline it fills the backdrop, draws the sprite line, then overlays nontransparent fixed-layer pens using palette lookup. Continue this bounded shape for required composition and palette/scroll fixes. Add temporal scanline/event state only if a reproducible required scene effect fails and evidence ties it to time-varying writes.

```c
if (pitch_bytes < row_bytes ||
    pitch_bytes > (SIZE_MAX - row_bytes) / (size_t)(height - 1u))
    return GN_STATUS_INVALID_ARGUMENT;
const size_t required = pitch_bytes * (size_t)(height - 1u) + row_bytes;
if (pixel_capacity_bytes < required) return GN_STATUS_INVALID_ARGUMENT;
...
gn_mvs_draw_sprite_line(image, sprites, y_zoom, decoded_size,
                        sprite_address_mask, scanline, row);
...
if (pens[pixel] == 0u) continue;
const uint32_t color = gn_mvs_palette_xrgb(image, palette_base + pens[pixel]);
memcpy(row + x * sizeof(color), &color, sizeof(color));
```

The private interface in `src/sdk_private.h:11-18` already states the renderer contract: caller-owned storage, observation only, no guest execution and no time advance. Preserve this seam if a temporal or test-only observation is added; avoid widening the public API solely for the local runner.

### `src/libretro/libretro_core.c` — adapter input and content-specific AV

**Analog:** `src/libretro/libretro_core.c` lines 19-21, 137-145, and 286-353.

`retro_run` polls once, builds a complete MVS held mask from RetroPad state, submits it to the native instance, runs one modeled MVS frame, renders through the same private function, and calls the video callback only after successful work. Add P1 directions and A-D at this adapter seam and publish descriptors there. Keep Select/Coin1 and Start/P1 Start mapping intact. The adapter's 60 Hz AV value is shared with the public fixture today; select the source-qualified MVS rate for MVS content while preserving the fixture's existing 60 Hz contract.

```c
input_poll_cb();
if (instance_is_mvs) {
    uint32_t input_mask = 0u;
    if (input_state_cb(0u, RETRO_DEVICE_JOYPAD, 0u,
                       RETRO_DEVICE_ID_JOYPAD_SELECT) != 0)
        input_mask |= GN_MVS_INPUT_COIN1;
    if (input_state_cb(0u, RETRO_DEVICE_JOYPAD, 0u,
                       RETRO_DEVICE_ID_JOYPAD_START) != 0)
        input_mask |= GN_MVS_INPUT_P1_START;
    if (gn_set_mvs_inputs(instance, input_mask) != GN_STATUS_OK) { ... }
    const gn_status status = gn_run_mvs(instance, GN_MVS_FRAME_CYCLES, &run);
    ...
    video_cb(pixels, GN_FRAME_WIDTH, GN_FRAME_HEIGHT, GN_FRAME_PITCH);
}
```

The existing bounded MVS video checkpoint is logged after a successful callback, which is a useful lower bound on frontend progress. It does not report which input mask the adapter sampled; add only small bounded diagnostics if needed to bind selected input changes to video progress. Keep physical device binding, keyboard events and screenshot timing in the frontend harness.

### `tools/mvs/mvs_qualify.c` and `tools/mvs/qualify_local_boot.py` — bounded native schedule

**Analogs:** `tools/mvs/mvs_qualify.c` lines 19-38, 319-345, 386-427, 965-1024, and 1070-1168; `tools/mvs/qualify_local_boot.py` lines 1539-1684 and 1722-1905.

The C runner already has a bounded `input_script`, strict decimal/frame parsing, one native frame at a time, protocol observation, selected output paths, and first-fault reporting. Its current script expresses ordered coin/start edges inside a 64-frame prelude and ordinary execution returns at the BIOS P1-start indication. Extend that same bounded schedule to represent held masks, releases and simultaneous controls at frame indices, then continue to the selected active-scene/checkpoint frames. Keep malformed, duplicate/out-of-order, overflow and over-limit schedules as explicit errors. Preserve requested-versus-completed frame counts and the existing first-fault payload; do not turn the runner into a debugger or general trace service.

The Python wrapper first verifies importer/qualifier freshness and selected-media identity, invokes the bounded runner with a host timeout and capped output, validates its JSON, and keeps private reports/captures under ignored local paths. Extend only the existing command/schema needed for the Phase06 schedule and checkpoints. Project public output to finite safe tokens; retain exact private identities and images locally. Do not invoke the private scenario during planning or pattern mapping.

```python
native_command = [qualifier_command, str(normalized)]
if scripted_start:
    native_command.extend(("--input-script", SCRIPTED_START_INPUT_SCRIPT))
...
execution = execute(
    native_command, capture_output=True, text=True, check=False,
    timeout=NATIVE_QUALIFICATION_TIMEOUT_SECONDS,
)
```

### `tests/mvs/test_mvs.c` and `tests/mvs/test_mvs_qualification.py` — independent seam regressions

**Analogs:** `tests/mvs/test_mvs.c` lines 613-880 and 1863-2150; `tests/mvs/test_mvs_qualification.py` lines 2281-2416 and 2590-2645.

`test_mvs.c` builds original synthetic guests, loads separate native instances, changes input masks between guest runs, and asserts actual register values and source-semantic progress. The current cases cover Coin1/Start, active-low status bytes, isolation, reset, unsupported masks and negative controls. Reuse its guest-builder and lifecycle pattern for P1 control-lane reads, widths/mirrors, releases, simultaneous/opposing lines, and renderer pixels for whichever general behavior changes. Keep every game-specific claim outside these public synthetic fixtures.

```c
assert(gn_set_mvs_inputs(instance, GN_MVS_INPUT_COIN1) == GN_STATUS_OK);
assert(io_status_byte(instance, UINT32_C(0x320001)) == UINT8_C(0x1e));
assert(io_status_byte(isolated, UINT32_C(0x320001)) == UINT8_C(0x1f));
...
assert(gn_set_mvs_inputs(instance, UINT32_C(0x80000000)) ==
       GN_STATUS_INVALID_ARGUMENT);
```

The Python contract suite exercises the real runner and its report validator, including malformed and over-bound options, timeout/fault outcomes, and the distinction between requested and completed video frames. Add cases alongside those for schedule order, held/released masks, checkpoint bounds and safe report projection. Existing `mvs_synthetic_trace`, `mvs_callback_contract`, and `mvs_board_behavior` registrations are sufficient; no new framework or target is required by research.

### `tests/libretro/retroarch_smoke.py` — partial frontend analog

**Analog:** `tests/libretro/retroarch_smoke.py` lines 464-475, 1120-1265.

Reuse the pinned-version check, fresh configuration, bounded process lifecycle, video-checkpoint wait, software screenshot capture and private identity/report handling. The existing keyboard/screenshot contrast checks are for the public marker fixture; selected MVS currently records its input response as `not-classified`. Therefore it does not yet provide an MVS observed-input-to-video binding. Build that binding from adapter-observed mask changes plus successful MVS video callbacks/checkpoints; keep screenshots as interval observations unless the submitted frame is directly matched.

### `docs/mvs-media.md` — evidence and limitation documentation

Extend the existing MVS source register and modeled-limits sections with the exact input, frame-rate and renderer evidence admitted by implementation, plus residual limitations attached to affected observations. Keep immutable source revisions and oracle ancestry explicit. State the selected scenario and observed outcome narrowly; never place private media identities, hashes, captures or machine paths in this tracked document.

## Shared Patterns

Keep input held state per instance and send the adapter's complete mask each poll so release is explicit (`glueyneo.h:249-252`, `instance.c:2358-2370`, `libretro_core.c:292-311`). Advance MVS time from executed cycles and preserve the public fixture's separate AV rate (`instance.c:2502-2532,2749`, `libretro_core.c:137-145`). Preserve typed first faults, bounded work counts, JSON validation, and local-only private outputs (`mvs_qualify.c:838-905,965-1024`, `qualify_local_boot.py:835-854,1539-1684`).

## No Analog Found

| File/Behavior | Role | Data Flow | Reason |
|---|---|---|---|
| MVS frontend sampled-input binding to the active gameplay image in `tests/libretro/retroarch_smoke.py` | test | event-driven | Existing MVS automation waits for video progress and captures title output; existing keyboard input causality is for the unrelated GNFX marker. Add the smallest adapter-observed input/video diagnostic and keep frontend key submission separate from guest sampling. |
| Time-varying MVS video writes, if the selected scene demonstrates a required miss | model | event-driven | Current renderer snapshots final video state. There is no existing raster event renderer to copy; add event/scanline support only after a reproducible scene observation identifies the missing behavior. |

## Metadata

**Analog search scope:** `include/glueyneo`, `src`, `tools/mvs`, `tests/mvs`, `tests/libretro`, `docs`.
**Files scanned:** 11 relevant tracked implementation, test, and documentation references; no untracked runtime mirror used.
**Pattern extraction date:** 2026-10-20
