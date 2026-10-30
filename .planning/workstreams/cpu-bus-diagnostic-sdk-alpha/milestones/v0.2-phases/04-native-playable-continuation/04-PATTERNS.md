# Phase 04: Native playable continuation - Pattern Map

**Mapped:** 2026-10-25  
**Files analyzed:** 16 inferred touchpoints (the phase docs leave file split and API names open)  
**Analogs found:** 14 / 16 (9 role/flow matches, 5 partial analogs)

The phase contract proposes new public capture/restore symbols, a private canonical codec, cached normalized-media identity, nested CPU/chip codecs, and continuation evidence. None of those snapshot APIs or formats exists yet. Candidate new paths below are planning aids, not locked names. Existing files and symbols cited here were checked with `git ls-files` and are tracked source, not runtime mirrors.

## File Classification

| New/Modified File or Touchpoint | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `include/glueyneo/glueyneo.h` | provider | request-response | `gn_mvs_audio_capacity_v1`, `gn_mvs_advance_frame_v1` in the same header | role + flow |
| `src/instance.c` | service | request-response, transform | MVS load candidate construction and per-instance lifecycle | role + flow |
| `src/sdk_private.h` | model | transform | `gn_image`, `gn_mvs_calendar`, `gn_mvs_sound` | role + flow |
| `experiments/owned_cpu/cpu.h` and `cpu.c` (consulted seam; touch only if required) | component | transform | private CPU capture/restore record | role + flow; test-only contract |
| `src/chips/z80_candidate.h` and `.c` | component | transform | private Z80 capture/restore record | role + flow; validation is incomplete for hostile input |
| `src/chips/ym2610_candidate.h` and `.cpp` | component | transform | C wrapper around private `ymfm::ym2610` and timer interface | partial; wrapper has no snapshot API |
| `src/state_codec.c` / `.h` (candidate new path; exact split open) | utility | transform | explicit-endian fixture readers/writers in `src/instance.c` and `tests/fixture/public_sound_guest.c` | partial; no exact bounded state codec |
| SHA-256 implementation and provenance/notice path (new path TBD) | utility | transform | `tests/chips/check_z80_source.py`, `third_party/ymfm/NOTICE.md` | partial provenance only; no C SHA-256 or KAT analog |
| `tests/sdk/test_state.c` (candidate new path, or extend `test_sdk.c`) | test | request-response | `tests/sdk/test_sdk.c` MVS output snapshots; `tests/owned_cpu/test_state.c` continuation witness | partial; CPU-only witness is narrower |
| `tests/fuzz/state_mutation.c` (candidate new path, or extend `sdk_mutation.c`) | test | transform | `tests/fuzz/sdk_mutation.c` | partial; existing parser mutations cover media, not state |
| Fresh-process/build-exchange test driver and small native runner (paths TBD) | test | batch, request-response | `tests/sdk/controls.py` subprocess runner plus `owned-debug`/`owned-release` presets | none for state exchange |
| Local private MVS continuation driver (path TBD; extend only if useful) | utility | batch, file-I/O | `tools/mvs/qualify_local_boot.py` private-input runner | none for native state continuation |
| `CMakeLists.txt` | config | batch | registered SDK, mutation, fault and fixture targets | role + flow |
| `CMakePresets.json` | config | batch | existing `owned-debug` / `owned-release` pair | role + flow; reuse before adding presets |
| `.github/workflows/ci.yml` | config | batch | current changed-path classifier and `tools/verify_sdk.py --suite` matrix dispatch | role + flow; update suite selection only if needed |
| `docs/ownership-and-errors.md`, `docs/testing.md` | utility (contract documentation) | request-response, batch | current ownership/error contract and focused CTest instructions | role + flow |

## Pattern Assignments

### Public API and native lifecycle

**Analog:** `include/glueyneo/glueyneo.h` lines 282-295, 359-366.

The header exposes an opaque instance, caller-owned buffers, lifecycle calls, and sized/versioned operations. The most relevant signatures are:

```c
GN_API gn_status gn_mvs_audio_capacity_v1(const gn_instance *instance,
                                         size_t *out_capacity_frames);
GN_API gn_status gn_mvs_advance_frame_v1(
    gn_instance *instance, const gn_mvs_frame_request_v1 *request,
    size_t request_size, gn_mvs_frame_result_v1 *out_result,
    size_t result_size);
```

Use this as the style for additive query/capture/restore declarations: explicit sizes, stable `gn_status`, and documented ownership/alias/error behavior. The API names, compatibility types, and payload format are new; preserve the existing audio and load symbols. The adjacent contract at lines 282-286 states that inputs are borrowed only through the call and instances are non-reentrant.

### Per-instance state, image loading, and commit

**Analogs:** `src/sdk_private.h` lines 276-355, 462-491; `src/instance.c` lines 2350-2464, 2491-2509, 3029-3060, 3826-3840.

`gn_image` owns the mutable MVS memory and counters. `gn_mvs_sound` mixes canonical machine fields with borrowed ROM pointers, chip handles, callback/output sink pointers, and per-call scratch; the state model at `sdk_private.h:307-355` is the inventory to classify, not a wire record. Exclude/rebind host pointers and transient output state, while retaining fields that affect later observations, frame carry, timer deadlines, PCM history, and protocol state.

MVS loading already constructs an isolated `candidate`, allocates and fills its buffers, cleans the candidate on failure, and swaps it into the instance only after initialization succeeds (`instance.c:2416-2451,2491-2509`). That is the closest atomic-staging pattern. Its final whole-image swap frees the previous `mvs_save_ram`; state restore must keep the destination backup-RAM allocation/address and host persistence ownership stable, so do not reuse the whole-image replacement step as-is. Stage fallible parsing/allocation first, then copy into the retained destination storage and commit only after every check succeeds.

Frame code confirms which fields are transient: it installs the caller PCM sink before execution and clears sink, capacity and call counters before return (`instance.c:3826-3840`). Frame carry is persisted modulo the frame budget after actual execution (`instance.c:3037-3060`), so a snapshot must include that emulated phase even though active caller buffers are excluded.

### Canonical bytes and media normalization

**Partial analogs:** `src/instance.c` lines 1640-1647 and 2377-2463; `tests/fixture/public_sound_guest.c` lines 25-40; `tests/fixture/test_public_sound_guest.c` lines 55-82, 85-100.

Existing code spells out big-endian fields rather than dumping C objects:

```c
static uint32_t gn_read32_be(const uint8_t *bytes) {
    return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) |
           ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3];
}
```

The public sound-fixture writer uses the matching explicit `put_u32_be`/`emit16`/`emit32` style. Reuse explicit-width/endian arithmetic and `remaining = length - cursor` checks, but add a private cursor abstraction that bounds every read/write, initializes reserved bytes, enforces section limits, and requires exact nested consumption. The current readers are fixture/media helpers, not a complete hostile-input snapshot parser.

The loader validates role/size/layout constraints, applies word-swap transforms while copying bytes, then initializes a candidate (`instance.c:2377-2463`). For the new cached identity, hash the normalized loaded bytes in canonical role order and include presence/extent/profile metadata; do not hash caller order, paths, C structs, or the archive envelope. Current `gn_load_mvs_regions` retains input region order in its internal list, so canonical role ordering is new work.

### CPU, Z80, and YM2610 wrapper boundaries

**CPU analog:** `experiments/owned_cpu/cpu.h` lines 118-170; `tests/owned_cpu/test_state.c` lines 425-452, 544-555. The CPU record explicitly says it is private same-build continuation, not a public wire format. It enumerates registers, PC/stack/status, STOP/IRQ/reset/fault and cycle counters with capture/restore entrypoints. The test captures a witness, restores a separately owned CPU, then checks future execution and named omissions. Encode named fields individually; never write the `owned_cpu_state` object bytes.

**Z80 analog:** `src/chips/z80_candidate.h` lines 40-57; `src/chips/z80_candidate.c` lines 123-147. Capture copies version, `z80_t`, pins, and cycles; restore checks the version and pin mask before assigning them. This confirms the adapter seam and callback ownership boundary, but the current validation does not enumerate all valid decoder states or pointer-free canonical bytes. Add the private state codec and semantic checks without turning `z80_t` into a public format.

**YM2610 analog:** `src/chips/ym2610_candidate.cpp` lines 24-36, 212-246, 412-453; `src/chips/ym2610_candidate.h` lines 111-129; `third_party/ymfm/src/ymfm_opn.cpp` lines 1892-1903; `third_party/ymfm/src/ymfm.h` lines 402-456. The wrapper owns per-chip interface timing/timers and its own clock remainder outside the `ymfm::ym2610` traversal. `ym2610::save_restore` visits address/status/FM/SSG/resampler/ADPCM state; `ymfm_saved_state::read()` returns zero after the vector ends, with no length or error flag. Wrap that traversal in a bounded reader/writer with sticky underflow, exact consumption, and explicit allocation/exception mapping. Serialize wrapper timing too. Keep the existing C boundary and catch-all exception mapping (`ym2610_candidate.cpp:400-420`); the new wrapper state API is not present today.

`third_party/ymfm/NOTICE.md` lines 47-56 records source revision, mutable-state/callback inventory, allocation/exception behavior and serialization limits. Extend provenance/notice evidence if imported or copied code changes; retain the private C interface.

### Continuation tests, fixture witness, mutation, and OOM

**Continuation/output analog:** `tests/sdk/test_sdk.c` lines 1205-1220, 1302-1403. Existing MVS comparisons capture frame result, video activity, bus observation, sound observation, guest reply, elapsed cycles, pixel digest, and exact delivered PCM. `sdk_mvs_snapshot_equal` compares the result/observations and actual PCM bytes. Use this output shape to compare uninterrupted and restored futures; add full raw video equality/digest as needed, and deliberately seed nonzero clock/audio phases. The test already creates two distinguishable public-media owners and loads each independently.

**Rights-audited witness:** `tests/fixture/ORACLE.md` lines 3-35, 70-84; `tests/fixture/rights-manifest.json` lines 1-20, 48-57, 59-96; `tests/fixture/public_sound_guest.c`; `tests/fixture/test_public_sound_guest.c`. The generated GNMV fixture is original tracked C, its bytes are generated into ignored build output, the rights manifest binds source/assertion/output identities, and the oracle separates fixture semantics from hardware truth. Reuse this synthetic public fixture for CI continuation. Keep the selected commercial MVS scene as local/private evidence only; it does not replace the public test oracle.

**Mutation analog:** `tests/fuzz/sdk_mutation.c` lines 182-210, 414-498; `CMakeLists.txt` lines 850-894. The current harness snapshots a target and peer before hostile media/call sequences and proves rejections preserve both. Extend the strategy for state bytes: mutate outer and nested state fields, check bounded stable errors, then compare subsequent target continuation to an independent witness and verify peer and retained save-RAM address. The current target is media/call mutation only; state-parser coverage is new.

**OOM analog:** `tests/sdk/test_sdk.c` lines 2488-2577, 2614-2678; `docs/ownership-and-errors.md` lines 243-255. Test-only allocator failpoints sweep create/initial-load/replacement positions, check allocation accounting, and prove a rejected replacement retains the previous image. Reuse the private failpoint and post-failure witness style. Outer `gn_allocator` coverage does not inject failures inside Z80 `calloc` or ymfm C++ `new`/`vector`; add narrow wrapper failpoints or another explicit mechanism for those nested allocations before claiming OOM coverage.

### Fresh process, build exchange, local private run, docs, and CI

There is no tracked native state-import subprocess or build-exchange driver. `tests/sdk/controls.py` lines 272-305 supplies bounded child-process logging/timeout/termination mechanics, while `CMakePresets.json` lines 5-6 already supplies the named `owned-debug` and `owned-release` configurations. Build a small caller/runner pair that emits the caller-owned payload in one process/configuration, destroys all source owners, then imports it into a newly loaded instance in a fresh process. Reuse only the existing Debug/Release pair on the available host; record actual source/compiler/options/platform and both directions. Presets do not prove interchange by themselves.

`tools/mvs/qualify_local_boot.py` lines 24-47 and `tools/mvs/hybrid_gameplay.py` lines 1-5, 49-73 are the closest private-input operational patterns: explicit bounds, generated ignored output, and private-path handling. They do not exercise native snapshot import. A local continuation driver is therefore a new seam; keep commercial media and states outside tracked files/public CI, bound invocation/output, and emit sanitized identities/results.

For build integration, `CMakeLists.txt` lines 782-808 shows the SDK test target's strict C17, private test hooks, source/build identity definitions, and target-scoped warnings; lines 878-910 register CTest labels/timeouts for contracts, failures, mutation and isolation. Add focused continuation tests to this existing build/CTest path. `.github/workflows/ci.yml` lines 19-35 classifies changed paths and lines 102-107 dispatches the existing matrix through `tools/verify_sdk.py --suite`; extend its suite mapping only if the new test is omitted, and preserve the normal cold build. Do not add an exchange matrix beyond the approved single Debug/Release pair.

`docs/ownership-and-errors.md` lines 231-255 distinguishes public API behavior from private test hooks and describes failpoint commands; `docs/testing.md` lines 3-17 is the focused command/report style. Add one current native-state contract covering caller ownership, format/replay/save/ABI identities, compatible media/profile gates, limits, restore errors and tested exchange pairs. Update the CTest entrypoint documentation alongside behavior; leave file I/O and durable-save semantics to the host and later phase.

## Shared Patterns

### Ownership and error boundary

**Sources:** `include/glueyneo/glueyneo.h:282-286,345-364`; `docs/ownership-and-errors.md:84-100`. Keep the instance opaque, transfer bytes caller-owned and synchronous, return `gn_status`, and do not retain caller pointers or expose private paths/addresses in diagnostics. Set every output/count behavior explicitly for both success and failure.

### Stage before mutation

**Source:** `src/instance.c:2416-2451,2491-2509`. Use a private staging graph and clean it completely on parse/allocation error. The final restore commit must be non-failing and preserve the existing destination backup-RAM address/host persistence owner; this is a new adaptation beyond image load's whole-image swap.

### Provenance and oracle limits

**Sources:** `tests/chips/check_z80_source.py:14-41`; `third_party/ymfm/NOTICE.md:1-12,47-56`; `tests/fixture/ORACLE.md:70-100`. Pin imported source revision/digest, retain notice/license, inventory mutable state/callbacks, and say which assertions are fixture semantics vs. hardware evidence. The checker demonstrates source and notice verification, not a C digest KAT.

### Reusable CMake/CTest entrypoint

**Sources:** `CMakeLists.txt:782-808,878-910`; `CMakePresets.json:5-6`; `.github/workflows/ci.yml:19-35,102-107`. Prefer one target-scoped strict C17 test plus labeled CTest registration, then let the existing local/hosted suite dispatch consume it. Preserve private hooks on test-only targets and keep imported dependency warnings isolated.

## No Analog Found

These capabilities have no direct same-feature implementation analog. The byte-helper and provenance entries do have weaker role/flow references listed above.

| File or capability | Role | Data Flow | Reason |
|---|---|---|---|
| Canonical native snapshot reader/writer (candidate `src/state_codec.[ch]`) | utility | transform | No code today enforces a complete bounded section format with exact consumption and semantic checks. Fixture endian helpers are only partial examples. |
| C SHA-256 media identity plus known-answer tests/source selection | utility / test | transform | The repository has Python SHA-256 provenance/checking and test-only FNV digests, but no owned C SHA-256 implementation or C KAT suite. Keep source/revision/license and RFC/NIST KAT ancestry explicit when selected. |
| Fresh-process and Debug↔Release continuation exchange driver | test | batch | Existing subprocess tests exercise controls, not snapshot export/import across destroyed owners or configurations. |
| Native private-MVS continuation runner | utility | batch | Existing local MVS runners exercise import/frontend/play workflows; none is a native state continuation witness. |

## Metadata

**Analog search scope:** tracked `include/`, `src/`, `experiments/owned_cpu/`, `third_party/ymfm/`, `tests/`, `tools/mvs/`, `docs/`, `CMakeLists.txt`, `CMakePresets.json`, and `.github/workflows/ci.yml`.  
**Pattern extraction date:** 2026-10-25
