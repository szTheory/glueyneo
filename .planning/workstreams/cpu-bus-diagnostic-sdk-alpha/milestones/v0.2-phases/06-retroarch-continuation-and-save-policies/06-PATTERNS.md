# Phase 06: RetroArch continuation and save policies - Pattern Map

**Mapped:** 2026-10-27
**Files analyzed:** 8 likely touched/reused files
**Analogs found:** 8 / 8 files; actual RetroArch state/SRAM transactions are new

## File Classification

| Likely New/Modified or Reused File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `src/libretro/libretro_core.c` | component/adapter | request-response; streaming | Existing same-file MVS load/frame callbacks | Exact role; state/SRAM new |
| `src/sdk_private.h`, `src/instance.c` | private interface/component | request-response | `gn_private_mvs_*`; `gn_state_capacity_v1`; retained MVS allocation | Role-match |
| `tests/libretro/callback_harness.c` | test | request-response; streaming | Existing load/error/audio callback contract harness | Exact role |
| `CMakeLists.txt` | config | batch | Existing libretro callback and frontend smoke CTest registration | Exact |
| `tests/libretro/retroarch_smoke.py` | test utility | file-I/O; event-driven | Isolated RetroArch launch, local input, bounded observations | Role-match; no state/SRAM transactions |
| `tests/libretro/test_retroarch_smoke.py` | test | transform | Smoke config/parser/preflight unit tests | Exact role |
| `tests/fixture/public_save_guest.c` | test fixture | guest execution | Existing original MVS guest with deterministic SRAM A/B behavior | Exact; prefer reuse unchanged |
| `docs/first-playable-build.md` | operating guide | transform | Existing pinned RetroArch smoke instructions | Role-match |

`docs/native-state.md` and `docs/native-save.md` are the native contracts to cross-reference, not sources for frontend guarantees. No current document owns RetroArch's SRAM overwrite policy or supported autosave matrix. If the plan adds a dedicated frontend contract, there is no exact documentation analog. All analog source paths above were checked with `git ls-files` and are tracked.

## Pattern Assignments

### Adapter: `src/libretro/libretro_core.c`

**Imports and ownership** (lines 1-4, 26-34): includes public core API, pinned libretro header, and `sdk_private.h`; holds one static `gn_instance *instance` and MVS profile flag. Keep new behavior in this adapter and use the existing instance.

**Checked native query after successful load** (lines 467-480):

```c
size_t audio_capacity_frames = 0u;
if (gn_mvs_audio_capacity_v1(instance, &audio_capacity_frames) !=
        GN_STATUS_OK ||
    audio_capacity_frames == 0u ||
    audio_capacity_frames > GN_MVS_AUDIO_MAX_FRAMES ||
    audio_capacity_frames >
        SIZE_MAX / (sizeof(int16_t) * (size_t)2u)) {
    unload_instance();
    return reject_mvs(
        "glueyneo: MVS bundle rejected: audio capacity unavailable");
}
mvs_audio_capacity_frames = audio_capacity_frames;
instance_is_mvs = true;
```

Follow this status/bounds/cleanup shape for `gn_state_capacity_v1`: query after supported load, cache the content-bound size, and clear it in `unload_instance` (279-299). Keep GNFX's `GN_PROFILE_PUBLIC_FIXTURE` state opt-out; native state admits diagnostic and MVS MSX profiles only.

**Current callbacks** (lines 721-745): `retro_serialize_size` returns zero; serialize/unserialize return false; both memory accessors return `NULL`/0. These are opt-outs to replace only for loaded supported MVS content. Pass exact GNST bytes to native capture/restore and let native code validate/stage/commit. Expose only `RETRO_MEMORY_SAVE_RAM`; no adapter envelope or SRAM mirror.

The input observer guarded by `GLUEYNEO_MVS_INPUT_OBSERVATIONS` (lines 51-132) is the nearest opt-in instrumentation pattern. Existing video/audio callbacks copy raw pixels and submitted PCM in `tests/libretro/callback_harness.c:92-120`; `run_and_compare` compares the adapter frame with an independently advanced native instance (`:208-223`). If exact frontend output needs instrumentation, keep it opt-in, prove transparent forwarding and retain a production-core smoke.

### Private SRAM view: `src/sdk_private.h` + `src/instance.c`

Use the private per-instance declaration style shown by `gn_private_mvs_render_frame` (`src/sdk_private.h:20-27`) for a typed adapter-to-core pointer/size seam if needed. `src/instance.c:2856-2858` allocates `GN_MVS_SAVE_RAM_BYTES` (65,536 bytes); `:2130-2145` releases the same image-owned buffer. A successful or rejected state restore must not replace it.

`gn_state_capacity_v1` (`src/instance.c:3929-3954`) is the size authority and recognizes diagnostic or loaded MVS MSX state. Capture/restore declarations are in `include/glueyneo/glueyneo.h:451-464`.

**Do not copy** `gn_test_mvs_save_ram_address` (`src/instance.c:2510-2514`, `src/sdk_private.h:470`) into production: it is a test hook returning an address as `uintptr_t`, not a retained-memory API. No production raw pointer/size view currently exists; do not add a public mutable API.

### Callback tests and build: `tests/libretro/callback_harness.c`, `CMakeLists.txt`

`callback_harness.c:561-589` shows callback registration, `retro_init`, negative load cases, then valid fixture load. `:601-607` currently asserts serialization and raw-memory opt-outs; replace/add profile-specific checks, preserving GNFX opt-out. Reuse `run_and_compare` for differential frame checks. Add MVS cases for size stability, null/short/exact/oversized buffers, exact/truncated/trailing state, SRAM ID/extent, same pointer through accepted/rejected restores, and continued guest use.

`CMakeLists.txt:637-666` registers the C17 callback harness with strict warnings, sanitizer wiring, generated fixture dependencies, and named CTests. `:713-724` demonstrates an opt-in instrumented adapter target while shipping behavior stays default-off. Follow these patterns; no new test dependency is justified.

### Actual frontend and its tests: `tests/libretro/retroarch_smoke.py`, `test_retroarch_smoke.py`

Smoke identity is pinned at `retroarch_smoke.py:31-36`; `write_frontend_config` isolates save/state/system/cache/log destinations (`:1894-1943`); `run_smoke` uses a fresh `TemporaryDirectory` and `refuse_stacked_launch` (`:2828-2848`). `running_retroarch_pids` (`:1946-1966`) fails closed on uncertain process enumeration. Reuse local UI/key control, bounded child cleanup, isolated directories and identity recording.

For test-only parsing, `parse_mvs_input_observations` (`:911-960`) bounds record count/bytes and rejects malformed or reordered data; `_active_png_framing_is_valid` (`:1676-1713`) bounds file size, chunks, offsets and framing. Use these as idioms for a narrow RASTATE `MEM` extractor; production core input remains GNST. `test_retroarch_smoke.py:383-410` shows `TemporaryDirectory` config assertions and CTest-supplied synthetic observer tests. Add parser negative cases there.

The existing selected-scene command explicitly passes `--sram-mode=noload-nosave` (`retroarch_smoke.py:2583-2585`), so it cannot be reused as save evidence. Add an opt-in real transaction path. Exercise state/load/undo for both `block_sram_overwrite` settings with `autosave_interval=0`; qualify nonzero periodic autosave/restart separately without restore/undo or unsynchronized external writes.

### Fixture and user instructions

`tests/fixture/public_save_guest.c:73-131` builds distinct guest SRAM A/B writes and a non-faulting tail; `:138-165` validates and rebuilds the original GNMV bundle. Reuse this guest for actual frontend load/writeback/fresh-restart consumption rather than inventing a game-save feature.

`docs/first-playable-build.md:48-71` is the nearest operating-guide analog for pinned app/core identity, direct smoke invocation and process/UI limits. Update or link its frontend instructions. Keep raw SRAM, GNST and GNSV claims distinct using `docs/native-state.md` and `docs/native-save.md` as native-contract references.

## Shared Patterns

- **Ownership:** `src/libretro/libretro_core.c:279-299` unloads and destroys the instance before clearing adapter state. Preserve content-bound size through reset/restore/fault; clear only on unload/replacement. Keep the frontend pointer bound to the original allocation until its retention ends.
- **Error handling:** validate adapter preconditions, delegate state validity to the native API, return false for callback failure, and use the existing load-failure cleanup path. Do not parse GNST twice or claim rollback beyond native guarantees.
- **Evidence:** bind runs to exact app/core/content/config identity, isolate frontend paths, fail closed on unsafe process state, and preserve unknown/blocked outcomes. Native witness, actual RetroArch transaction and private MVS-scene continuation are separate evidence tiers.
- **Policy limit:** no evidence found for concurrent threaded autosave plus state restore/undo in the pinned frontend. Keep those operations separate as CONTEXT.md specifies.

## No Analog Found

| File/behavior | Role | Data Flow | Reason |
|---|---|---|---|
| Actual RetroArch save/load/undo and fresh restart transaction | test utility | event-driven; file-I/O | Existing smoke only has load/input/unload; no state/SRAM transaction. Extend its pinned, isolated local workflow. |
| Test-only RASTATE `MEM` payload extractor | utility | file-I/O; transform | No frontend-state parser exists. Keep it bounded and out of production core. |
| Production retained SRAM pointer/size view | private interface | request-response | Only current address helper is test-only; add a typed private seam if required. |
| Frontend state/SRAM policy contract | documentation | transform | No current document owns `block_sram_overwrite` behavior or the supported autosave matrix. Closest references are native-state/native-save and the frontend operating guide. |

**Search scope:** tracked `src/`, `include/`, `tests/libretro/`, `tests/fixture/`, `tests/sdk/`, `CMakeLists.txt`, and `docs/`.
**Pattern extraction date:** 2026-10-27
