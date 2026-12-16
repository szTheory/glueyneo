# Phase 07: Sound and Scenario Qualification - Pattern Map

**Mapped:** 2026-10-23
**Files analyzed:** 21 current or inferred paths
**Analogs found:** 19 / 21 (partial analogs are identified below)

All source analogs below were confirmed as tracked by `git ls-files`. The proposed audio module and sound fixture filenames are illustrative: research delegates final names and the production converter design.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `include/glueyneo/glueyneo.h` | route | request-response | `gn_advance_frame` contract | role-match |
| `src/sdk_private.h` | model | streaming | `gn_mvs_sound` and `gn_image` state | role-match |
| `src/instance.c` | controller | request-response | `gn_advance_frame`, `gn_mvs_run_frame_budget` | partial |
| `src/mvs/mvs_bus.c` | service | streaming | `gn_mvs_sound_advance` | exact seam |
| `src/chips/ym2610_candidate.h/.cpp` | service | streaming | `ym2610_candidate_clock` | exact seam |
| `src/audio/` (new, e.g. `mvs_pcm.c`) | service | transform/streaming | no PCM converter; YM sample sink is nearest seam | no converter analog |
| `src/libretro/libretro_core.c` | adapter | request-response/streaming | GNFX audio callback branch | partial |
| `tests/fixture/public_sound_guest.c` (new) | fixture utility | batch/transform | `tests/fixture/public_guest.c` | partial |
| `tests/fixture/test_public_sound_guest.c` (new) | test | request-response/streaming | `tests/fixture/test_public_guest.c` | role-match |
| `tests/chips/test_ym2610.c` | test | streaming | current sample admission tests | exact seam |
| `tests/mvs/test_mvs.c` | test | streaming/request-response | sound clock/source tests | role-match |
| `tests/libretro/callback_harness.c` | test | event-driven | existing native/libretro harness | role-match |
| `tests/sdk/test_sdk.c` | test | event-driven | `sdk_isolation_suite` | role-match |
| `tools/mvs/mvs_qualify.c` | utility | batch/scenario | private guest fetch-trace evaluator | role-match |
| `tools/mvs/qualify_local_boot.py` | utility | event-driven | selected-media and active-scene orchestration | exact role, no sound oracle |
| `tests/libretro/retroarch_smoke.py` | test/tool | event-driven | actual pinned frontend smoke/replay | partial |
| `CMakeLists.txt` | config | batch | public-fixture, callback, package test wiring | exact |
| `.github/workflows/ci.yml` | config | batch | existing matrix and SDK evidence lanes | exact |
| `tests/consumers/CMakeLists.txt` | test/config | request-response | installed C consumer target | role-match |
| `tests/consumers/test_playable_install.py` | test | request-response | installed public fixture consumer | role-match |
| `docs/mvs-media.md`, `tests/fixture/ORACLE.md`, rights/audio docs | documentation | batch | current media/fixture contracts | no code analog |

## Pattern Assignments

### Public MVS frame/audio contract — `include/glueyneo/glueyneo.h`, `src/instance.c`

**Analogs:** `include/glueyneo/glueyneo.h:285-306`; `src/instance.c:3500-3523,3524-3552`.

`gn_advance_frame` documents caller-owned buffers, fixed output metadata, validation before guest mutation and exact progress reporting. Its implementation validates profile, pointers, dimensions, pitch overflow and required capacity before resetting/executing the fixture CPU. Mirror the preflight ordering, checked arithmetic and zeroed result convention for the new call, with distinct/versioned MVS request/result structs.

```c
/* Existing GNFX v1 contract; keep its layout and semantics. */
GN_API gn_status gn_advance_frame(gn_instance *instance,
                                  const gn_frame_request *request,
                                  gn_frame_result *out_result);
```

The existing function is a **partial** behavior analog only: it rejects non-fixture images, restarts the tracer CPU each frame, reports zero audio, and advances 200,000 cycles at 60 Hz. Do not extend its unsized structs or copy those timing/reset semantics into the MVS API. Existing MVS frame execution is private `gn_mvs_run_frame_budget` (`src/instance.c:2883-2910`), which carries instruction overshoot and runs from logical 202,752-cycle budgets.

### Instance-owned sound state and sample capture — `src/sdk_private.h`, `src/mvs/mvs_bus.c`, `src/chips/ym2610_candidate.{h,cpp}`

**Analogs:** `src/instance.c:157-160`; `src/sdk_private.h:300-341`; `src/mvs/mvs_bus.c:556-608`; `src/chips/ym2610_candidate.h:74-78`; `src/chips/ym2610_candidate.cpp:291-329`.

`gn_image` embeds `gn_mvs_sound` and its sound-step counter. `gn_mvs_sound` owns Z80/YM handles, sample ROM view, sound RAM, banks, command/reply, clock remainder and failure details. Keep mixer phase, converter history, pending bounded samples and callback userdata in the same per-instance lifetime; there is no production PCM converter to copy.

```c
const uint64_t scaled = main_cycles + sound->main_clock_remainder;
const uint64_t ticks = scaled / UINT64_C(3);
sound->main_clock_remainder = (uint8_t)(scaled % UINT64_C(3));
/* Advance YM to the Z80 bus edge before servicing that edge. */
const ym2610_candidate_status ym_status =
    ym2610_candidate_clock(sound->ym, 2u, samples, 1u, &produced);
```

Currently `samples[3]` are discarded in `gn_mvs_sound_advance`; retain them through a bounded per-instance sink without changing YM-before-Z80 ordering. The C wrapper initializes `*produced_frames = 0`, derives exact frames from the carried chip-clock remainder, and rejects insufficient capacity/null output before calling `advance_one_clock` (`ym2610_candidate.cpp:294-307`). Reuse that validate-before-mutate/error-count pattern. The wrapper emits int32 L/R/SSG triplets (header lines 74-77); it does not mix or resample.

### Mixer/converter — new `src/audio/` module

**Analog:** none for deterministic PCM conversion. The closest input contract is `ym2610_candidate_clock`; it provides bounded native chip samples, not consumer-ready PCM.

Keep channel mixing, rational sample phase, filter history, delay and clipping in a small C module with explicit input/output counts. The 12/125 ratio, mix weights, rounding, coefficient table, 224-tap candidate and signal limits in `07-RESEARCH.md` are proposals, not established local patterns or accepted values. Freeze arithmetic from independent derivation and test it at this seam; do not use implementation output as its own golden. New converter tests should cover count, split/whole continuity, channel routing, DC/tones, aliasing, clipping and release controls.

### Libretro delivery — `src/libretro/libretro_core.c`

**Analog:** `src/libretro/libretro_core.c:531-551`.

The adapter already delivers nonempty GNFX PCM through the batch callback and falls back to per-sample delivery:

```c
if (result.audio_frames_produced > 0u) {
    if (audio_batch_cb != NULL) {
        (void)audio_batch_cb(audio_samples, result.audio_frames_produced);
    } else if (audio_cb != NULL) {
        for (size_t frame = 0u; frame < result.audio_frames_produced; ++frame)
            audio_cb(audio_samples[frame * 2u], audio_samples[frame * 2u + 1u]);
    }
}
```

Critical trap: current MVS `retro_run` runs the core and renders video, then returns at lines 430-522 before reaching this GNFX callback branch. Route both consumers through the new native MVS output. The current `GN_AUDIO_MAX_FRAMES` buffer is 800 frames (`libretro_core.c:21,37`), based on the silent tracer; do not reuse it as a qualified MVS capacity. Callback harness acceptance is only an adapter seam, never evidence that RetroArch or an audio device played the samples.

### Public fixture and signal tests — `tests/fixture/`, `tests/chips/`, `tests/mvs/`

**Analogs:** `tests/fixture/public_guest.c:14-52`; `tests/fixture/test_public_guest.c:63-90,136-214`; `tests/chips/test_ym2610.c:106-160`; `tests/mvs/test_mvs.c:4207-4262`.

The tracked public fixture builder writes explicit big-endian envelope fields and original 68000 bytes; the test loads the generated bytes through the public API and checks a fixed input trace plus wrong/no-input controls. CMake builds and writes the fixture from this source, rather than checking in generated ROM bytes. Reuse the rights/oracle sidecars (`tests/fixture/ORACLE.md`, `rights-manifest.json`) for a separately named sound fixture so the accepted silent tracer remains unchanged.

The YM admission test demonstrates two independently created chips with distinct callback userdata, repeatable clock/register traces, non-silent signal detection and instance interleaving. `test_mvs.c::check_sound_clock_and_sources` uses original synthetic BIOS/cart programs, proves selector/reset behavior and checks that every partition of up to 100 main cycles gives the same Z80 continuation and remainder. These are component/seam patterns; neither is a guest main-CPU-to-audio fixture. Current YM test asserts nonzero/hash for admission, which is insufficient as a phase sound oracle; add independent frequency/routing/envelope/control assertions rather than copying that criterion.

### Native/libretro parity, CTest wiring and installed consumers

**Analogs:** `tests/libretro/callback_harness.c:41-67,80-105,182-237`; `CMakeLists.txt:493-558,620-661`; `tests/consumers/CMakeLists.txt:1-21`; `tests/consumers/test_playable_install.py:22-61`.

The callback harness builds a native reference instance from the same generated fixture bytes, injects equivalent input and compares callback video against native output, then checks unload/reload and malformed-load recovery. Extend this seam with same-boundary MVS frame/input/audio comparisons and batch versus per-sample delivery, including zero/short batch consumption. Existing tests are currently silent and explicitly expect zero audio callbacks.

CTest registration to extend/reuse:

- `ym2610_admission` wraps `ym2610_admission_test` through `tests/chips/check_ym2610.py` (`CMakeLists.txt:468-490`).
- `public_guest_contract`, `public_guest_trace`, `public_guest_negative_left`, and `public_guest_negative_none` share the generated `public-playable.bin`; `libretro_callback` depends on `glueyneo-public-fixture`, links the core and adapter, then consumes the same file (`493-558`).
- Existing MVS anchors include `mvs_synthetic_trace`, `mvs_callback_contract`, `mvs_board_behavior`, and `mvs_input_observations` (`627-661`). Keep private game material out of these public clean-tree tests.
- Package checks are `sdk_package_build_static/shared` and `sdk_package_consumers_static/shared`, wired through `tests/consumers/check_package.py` (`959-992`). `tests/consumers/CMakeLists.txt` uses `find_package(Glueyneo ... EXACT CONFIG REQUIRED)` and links the public imported target `Glueyneo::glueyneo`; make static/shared consumer coverage exercise the new public symbol after install/relocation rather than relying only on in-tree linkage.

### Isolation — `tests/sdk/test_sdk.c`, `tests/chips/test_ym2610.c`

**Analogs:** `tests/sdk/test_sdk.c:1036-1095,1841-1884`; `tests/chips/test_ym2610.c:136-160`; general concurrent harness `tests/owned_cpu/test_isolation.c:46-90`.

`test_sdk.c` already compares isolated baselines, repeated/split calls, interleaved instances and barrier-based concurrent pairs (`sdk.isolation.interleaved-16-pairs`, `sdk.isolation.barrier-concurrent-16-pairs`), then checks cold failure recovery and teardown. YM tests supply per-instance callback userdata and interleaved output. Extend with two distinguishable full MVS instances, actual overlap, caller buffers and cumulative actual cycles at matching boundaries; compare guest observations, video and concatenated converted PCM, including carry/history and destroy/reset/load recovery. The current generic SDK fixture is diagnostic CPU evidence, not a substitute for MVS audio isolation.

### Private scenario and frontend evidence — `tools/mvs/qualify_local_boot.py`, `tools/mvs/mvs_qualify.c`, `tests/libretro/`

**Analogs:** `qualify_local_boot.py::run_active_scene_frontend` (`4000-4055`), `::run_selected_acceptance` (`4190+`), CLI constraints (`4635-4699`); private C evaluator target wiring at `CMakeLists.txt:680-694`; frontend receipt/replay tests at `tests/libretro/test_frontend_replay.py:20-78`.

The active-scene runner validates a frozen contract and core/source identity, then creates separately bound action/control runs for right, left, fire, combined and scroll. `run_selected_acceptance` separates selected import, native guest and actual pinned frontend outcomes. Extend these accepted bindings and first-fault diagnostics with private PCM windows aligned to sampled inputs and emulated progress; preserve ignored local reports and exact media identity. Do not add a second permission/publication controller.

`mvs_qualify` is linked to `glueyneo_runtime_static` because it reads private guest fetch traces; this is an appropriate pattern for a local-only evaluator. The installed RetroArch smoke/replay path is separate from the callback harness. Existing frontend evidence covers video/input and invocation identity, not active audio-device receipt or listening. Treat recorder/driver/device evidence as a new claim with an explicit observed stage; a callback count or pre-device WAV is not playback proof. Keep private game data, PCM, derived features and captures outside public CI.

### CMake and CI

**Analogs:** `CMakeLists.txt:468-558,620-661,959-992`; `.github/workflows/ci.yml:50-107,129-159`.

Follow target-based CMake: C17/no extensions, Unity, platform warning-as-error flags, existing sanitizer helper, named CTest cases with meaningful labels/timeouts. Reuse current fixture generation/dependencies and package verification instead of a new framework. For recurring audio faults, add an appropriately scoped `verify_sdk.py --suite matrix`/sanitizer lane as justified by cost; current CI already has Linux clang/gcc, macOS AppleClang, Windows MSVC, clang sanitizer and fuzz lanes. Public-content verification is a separate job. Do not place selected private-game runs in CI.

## Shared Patterns

### Validate before mutating; report bounded output

**Sources:** `src/instance.c:3503-3523`; `src/chips/ym2610_candidate.cpp:294-307`; `include/glueyneo/glueyneo.h:285-303`.

Initialize result counts, validate profile/format/pointers/size arithmetic/capacities, then execute. Make `NULL, 0` discard semantics explicit if chosen, keep chip time advancing without an unbounded queue, and never silently truncate qualified output. Preserve exact partial progress and failure details once execution starts.

### State follows the emulated instance

**Sources:** `src/instance.c:157-160`; `src/sdk_private.h:302-335`; `tests/sdk/test_sdk.c:1036-1095`.

Store chip capture, clock/sample remainder, filter history, queued bounded samples and fault state per image. Reuse distinct isolated baselines, named actual-time boundaries, interleaving, barrier concurrency and teardown checks. Do not infer reentrancy from a context handle or a chip-only test.

### Keep evidence stages separate

**Sources:** `tools/mvs/qualify_local_boot.py:4000-4055,4190+`; `CMakeLists.txt:534-558,1020-1029`.

Keep native-chip output, converted native PCM, libretro callback submission, pinned RetroArch recording and device playback as distinct observations. Bind private results to relevant code/config/media/input identities, and preserve pass/fail/unknown separately. Existing CTest/frontend checks do not yet provide audio-device evidence.

## No Analog Found

| File/capability | Gap |
|---|---|
| New PCM mixer/resampler implementation | No local production converter or checked coefficient provenance exists. `ym2610_candidate_clock` is only the bounded chip-sample input seam. |
| Guest-driven public MVS sound fixture | Existing original public guest is GNFX-only; existing sound tests bypass the main CPU command/latch path. Reuse both patterns but build a new fixture. |
| RetroArch audio playback/device observation | Existing callback and smoke paths do not establish active audio output or human-heard sound. Inspect the pinned build's available recorder and actual driver route during qualification. |

Research's proposed test names `public_sound_fixture`, `audio_converter`, `libretro_audio_contract`, and `mvs_audio_instance` are Wave 0 candidates, not registered tests. No code, test, private media or frontend run was changed or performed during this mapping pass.

## Metadata

**Analog search scope:** `include/`, `src/`, `tests/`, `tools/mvs/`, `tests/consumers/`, `CMakeLists.txt`, `.github/workflows/ci.yml`.
**Tracked-source check:** all named source analogs above are returned by `git ls-files`; no ignored runtime mirror paths are used.
**Pattern extraction date:** 2026-10-23
