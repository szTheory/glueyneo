# Phase 09: Last Blade 2 and Safe Progress - Pattern Map

**Mapped:** 2026-11-08
**Files classified:** 34 scope and support paths referenced by the phase context, research, and current plan artifacts
**Analogs found:** 33 / 34; the phase checkpoint is the only item without a useful code analog

The active replan is Plan 09-05. Its direct implementation seam is the existing
RetroArch qualification stack: `tools/mvs/qualify_local_lb2.py`,
`tests/libretro/retroarch_smoke.py`, `tests/libretro/test_lb2_frontend.py`,
`tools/mvs/bind_lb2_audio_route.py`, and the continuation/audio/rights docs.
The native profile, archive, bus, state, and callback files below are the
cross-checks for the acceptance claim; do not treat existing native tests or
the earlier Phase 09 implementation as a pass of the actual RetroArch route.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `include/glueyneo/glueyneo.h` | model/config | transform | same public MVS profile contract | exact-profile |
| `src/sdk_private.h` | model/private interface | request-response | `include/glueyneo/glueyneo.h` private-adjacent declarations | role-match |
| `src/host/mvs_archive.c` | utility/importer | file-I/O, transform | same bounded ZIP normalization path | exact |
| `tools/mvs/mvs_import.c` | controller/CLI | file-I/O, request-response | same native importer CLI | exact |
| `src/instance.c` | service/model | request-response, transform | staged MVS candidate load and state restore | exact |
| `src/mvs/mvs_bus.c` | service | transform, emulated-time | MVS bus and sound callbacks | exact |
| `src/libretro/libretro_core.c` | frontend adapter | event-driven, request-response | Libretro run/input/state/SRAM callbacks | exact |
| `CMakeLists.txt` | config | build/registration | existing target and CTest registration | exact |
| `tests/mvs/test_mvs.c` | test | transform, negative regression | LB2 profile and state contract tests | exact |
| `tests/mvs/test_mvs_qualification.py` | test | request-response, file-I/O | importer CLI contract tests | exact |
| `tests/libretro/state_safety.c` | test | event-driven, negative regression | callback state restore/rejection tests | exact |
| `tests/libretro/retroarch_smoke.py` | test/observer | event-driven, file-I/O | BSV producer, sampled callback observer, owned-process stdin | exact, single-port today |
| `tools/mvs/qualify_local_lb2.py` | controller/qualification tool | event-driven, file-I/O | existing route/audio/continuation mode runner | exact, foreground-keyed today |
| `tests/libretro/test_lb2_frontend.py` | test | transform, file-I/O | generated receipt and known-bad contract tests | exact |
| `tests/libretro/callback_harness.c` | test harness | event-driven | Libretro callback test harness | exact |
| `tools/mvs/bind_lb2_audio_route.py` | utility/receipt binder | file-I/O, transform | source-bound route/audio receipt binding | exact |
| `tools/mvs/frontend_replay.py` | test witness | transform | deterministic native reset-prefix/suffix witness | partial; not frontend input delivery |
| `tests/sdk/test_state.c` | test | transform, negative regression | native state identity/restore tests | exact |
| `tests/sdk/state_fixture.h` | test fixture | transform | generated state fixture helpers | exact |
| `tests/sdk/state_process.c` | test harness | process/file-I/O | native export/import child runner | exact process lifecycle; not RetroArch transport |
| `tests/sdk/test_state_exchange.py` | test/orchestrator | process/file-I/O | distinct exporter/importer witness | exact process lifecycle; not frontend acceptance |
| `docs/mvs-media.md` | documentation | transform | selected profile/media/resource contract | exact |
| `docs/audio-contract.md` | documentation | event-driven | callback PCM ownership and bounded LB2 comparison | exact |
| `docs/frontend-continuation.md` | documentation | event-driven, process/file-I/O | state restore and SRAM policy matrix | exact |
| `docs/native-state.md` | documentation | transform | native state identity/restore contract | exact |
| `docs/native-save.md` | documentation | file-I/O | separate durable-save contract | exact |
| `docs/state-inventory.md` | documentation | transform | guest/host/rebuild/observation inventory | exact |
| `docs/ownership-and-errors.md` | documentation | request-response | native ownership and error vocabulary | exact |
| `docs/evidence-schema.md` | documentation/config contract | file-I/O, transform | private receipt identity and validation rules | exact |
| `docs/rights-inventory.md` | documentation/ledger | transform | `docs/evidence-schema.md` rights/provenance tables | role-match |
| `docs/first-play.md` | documentation | request-response | local content/load/progress instructions | exact |
| `README.md` | documentation | request-response | short entry-point linking to detailed usage | exact |
| `tests/fixture/rights-manifest.json` | test fixture/config | transform | current fixture manifest schema | exact |
| `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-03-CHECKPOINT.md` | planning evidence | event-driven/status | no code analog; use existing phase checkpoint format | none |

## Pattern Assignments

### Profile contract and native admission

**Files:** `include/glueyneo/glueyneo.h`, `src/sdk_private.h`,
`src/instance.c`, `src/mvs/mvs_bus.c`, `src/libretro/libretro_core.c`.

**Analog:** `src/instance.c` staged candidate creation/commit (lines
2847-3047), with the existing public profile contract in
`include/glueyneo/glueyneo.h` (lines 27-74).

The public header keeps profile IDs and resource extents explicit. Extend those
contracts additively; do not change MSX values or role ordinals:

```c
#define GN_MVS_PROFILE_MSX UINT32_C(0x4d53584d)
#define GN_MVS_PROFILE_LB2 UINT32_C(0x4c42324d)
#define GN_MVS_MAX_REGION_BYTES ((size_t)48u * 1024u * 1024u)
#define GN_MVS_MAX_MEDIA_BYTES ((size_t)64u * 1024u * 1024u)
#define GN_MVS_LB2_SAMPLES_BYTES ((size_t)0x1000000u)
#define GN_MVS_LB2_MAX_MEDIA_BYTES ((size_t)70u * 1024u * 1024u)
```

`src/instance.c` validates profile/version, exact extents and role uniqueness,
builds sound/CPU/state data in an owned candidate, and only swaps the live image
after every initialization step succeeds:

```c
if ((!is_v3 && version != GN_MVS_MANIFEST_VERSION &&
     version != GN_MVS_MANIFEST_VERSION_LEGACY) ||
    !gn_mvs_profile_supported(profile) ||
    (profile == GN_MVS_PROFILE_LB2 && !is_v3)) {
    return GN_STATUS_UNSUPPORTED_PROFILE;
}
...
*out_candidate = candidate;
return GN_STATUS_OK;
```

```c
static void gn_mvs_candidate_commit(gn_instance *instance,
                                   gn_image *candidate) {
    gn_image *previous = instance->image;
    candidate->save_owner = instance;
    instance->image = candidate;
    gn_mvs_save_load_committed(instance);
    gn_free_image(previous);
}
```

Source: `src/instance.c:2847-3023,3026-3047`. Preserve this staged
candidate-and-commit boundary for any new role/profile support. Keep MSLUGX
protection gated to `GN_MVS_PROFILE_MSX` (`src/instance.c:1234-1236,1561-1563`)
and use the bus's checked big-endian and bounded bank-window pattern
(`src/mvs/mvs_bus.c:148-189,192-255`). The sample callback checks its profile
extent before dereferencing and reports a native sound failure on invalid
access (`src/mvs/mvs_bus.c:444-465,596-627`).

For `src/libretro/libretro_core.c`, follow the adapter boundary: poll RetroArch,
map both controller ports into the core's public mask, deliver callbacks, and
delegate state to the native API. Existing two-port mapping is at lines
1318-1362; state serialization and raw SAVE_RAM exposure are at lines
1523-1591. Callback PCM remains submitted core output evidence, not proof of
physical playback.

### Host ZIP identity and normalized media

**Files:** `src/host/mvs_archive.c`, `tools/mvs/mvs_import.c`,
`tests/mvs/test_mvs.c`, `tests/mvs/test_mvs_qualification.py`, and
`docs/mvs-media.md`.

**Analog:** `src/host/mvs_archive.c:1095-1197,1199-1205,1240-1261,1303-1325`.
The current importer expands only bounded candidates, checks exact identity
metadata and geometry, records conflicting aliases as ambiguous, requires a
complete identity set, and writes an explicitly tagged normalized bundle.
Preserve raw/member/entry/combined expansion limits and the rule that one
complete normalized target image must remain after alias resolution. Never use
archive order or filename as a tie-breaker.

The bundle header already keeps profile identity explicit:

```c
memcpy(bundle, "GNMV", 4u);
put32(bundle + 4u, GNMV_VERSION_Y_ZOOM);
put32(bundle + 8u, profile == SELECTED_PROFILE_LB2
    ? GN_MVS_PROFILE_LB2 : GN_MVS_PROFILE_MSX);
put32(bundle + 12u, output_count);
```

Use its `source_expand`/identity/role normalization flow and `IMPORT_AMBIGUOUS`
errors. Do not move ZIP parsing, file access, CRC/hash work, or allocation
policy into the deterministic core. `tests/mvs/test_mvs.c` is the native
profile/layout regression analog; `tests/mvs/test_mvs_qualification.py` is the
closest importer CLI and malformed-input contract analog.

### State identity, rejection, and real frontend continuation

**Files:** `src/instance.c`, `src/libretro/libretro_core.c`,
`tests/libretro/state_safety.c`, `tests/mvs/test_mvs.c`, `tests/sdk/test_state.c`,
`tests/sdk/state_fixture.h`, `tests/sdk/state_process.c`,
`tests/sdk/test_state_exchange.py`, `docs/native-state.md`, `docs/native-save.md`,
`docs/state-inventory.md`, and `docs/frontend-continuation.md`.

**Analogs:** `src/instance.c:4123-4168` validates the state format and replay,
profile, configuration, and media identities before applying state;
`tests/mvs/test_mvs.c:7554-7626` checks LB2 state/profile/save identity;
`tests/sdk/test_state_exchange.py:550-624` requires the exporter to exit before
a distinct importer starts and compares the independent witness trace.

Keep profile/config/media/state/replay/save/ABI identities separate. Use the
existing native staged restore and failure-atomicity tests for incorrect or
cross-profile states. The SDK process exchange is only the independent native
witness pattern: the acceptance path still must serialize a state file through
RetroArch, terminate the exporter frontend, start a fresh frontend, restore the
same content/BIOS/config, and compare guest/video/audio-callback/time suffixes.
Run historical-SRAM and preserve-current-SRAM as separate policy outcomes,
with autosave disabled and distinct known SRAM. Do not infer state continuation
from payload parsing, save-RAM survival, or a same-process restore.

### D9-07: input-only BSV through actual RetroArch

**Files:** `tests/libretro/retroarch_smoke.py`,
`tools/mvs/qualify_local_lb2.py`, `tests/libretro/test_lb2_frontend.py`,
`tools/mvs/frontend_replay.py`, `tools/mvs/bind_lb2_audio_route.py`,
`tests/libretro/callback_harness.c`, and `CMakeLists.txt`.

**Analog:** `tests/libretro/retroarch_smoke.py:5765-5814,6158-6178` for
input-only BSV generation and `--play-replay`; lines 1887-1913 for the owned
process stdin channel. The current BSV producer is explicitly P0-only: its
mask domain is `0..1023`, every event is encoded with port `0`, and each frame
has keyed joypad events. Extend the producer to encode P1 and P2 separately,
retain the neutral bootstrap and finite horizon, and reject malformed schedules.
Do not treat that existing single-port helper or
`tools/mvs/frontend_replay.py` as proof that RetroArch delivered both players'
controls.

```python
if (not isinstance(masks, list) or not 2 <= len(masks) <= 8192 or
        any(type(mask) is not int or not 0 <= mask <= 1023 for mask in masks) or
        masks[0] != 0):
    raise SmokeBlocked("input-replay", "invalid bounded replay masks")
...
output.extend(struct.pack("<BH", 0, 16))  # no keyboard; 16 keyed joypad events
for identifier in range(16):
    output.extend(struct.pack("<BBBBHh", 0, 1, 0, 0, identifier, value))
```

Source: `tests/libretro/retroarch_smoke.py:5765-5814`. Compare every sampled
`retro_input_state` mask against the requested two-port schedule, including
credit/start/selection, P1 movement/attack/release, and neutral capture frames.
Route acceptance must still check semantic title/selection/active-match
predicates and real video and audio callbacks.

The process-local command sender validates one command against an explicit
allowlist, writes an ASCII newline, checks the complete write, and records the
command (`tests/libretro/retroarch_smoke.py:119-123,1887-1913`). Keep `SAVE_STATE`
and `LOAD_STATE` on this owned stdin pipe; extend the allowlist only for the
documented `HALT_REPLAY` and `PLAY_REPLAY_SLOT` lifecycle commands needed by the
route. Stop the initial replay at the completed-frame, neutral checkpoint;
after fresh-process state load, start a separate bounded suffix. A replay file
and a state file are distinct artifacts and identities.

The existing LB2 route invokes keyboard preflight and foreground focus before
gameplay (`tools/mvs/qualify_local_lb2.py:5940-5946,6049-6054`). D9-07's
simulated path must remove that dependency only for controls that BSV and
process-local commands demonstrably replace. Do not change Accessibility
settings. Source support does not prove that the installed pinned binary has
BSV/stdin features, that its two-port mapping matches, or that callbacks keep
advancing without foreground focus. Those exact binary/core/content/BIOS/config
checks remain unresolved until the authorized actual-frontend route.

### Receipt validators, tests, and audio binding

**Files:** `tools/mvs/qualify_local_lb2.py`,
`tools/mvs/bind_lb2_audio_route.py`, `tests/libretro/test_lb2_frontend.py`,
`tests/libretro/retroarch_smoke.py`,
`tests/libretro/callback_harness.c`, `tests/fixture/rights-manifest.json`,
and `CMakeLists.txt`.

**Analogs:** `tools/mvs/bind_lb2_audio_route.py:29-58,86-115,153-179,217-287`
ties the audio pair to the exact route identity and input timeline;
`tests/libretro/test_lb2_frontend.py:29-75,951-986` uses owner-only generated
scratch inputs and one-at-a-time known-bad receipt mutations; `CMakeLists.txt`
registers `libretro_lb2_route_contract` and
`libretro_lb2_fresh_process_contract` at lines 1915-1920.

Keep per-mode receipt validation strict and source-bound. Tests should prove
the validator rejects wrong sampled masks, changed replay suffixes, stale or
wrong-process state, mismatched route/audio input timelines, and either SRAM
policy's missing witness while keeping unrelated fields valid. Use only
generated clean/known-bad evidence in public tests. The validator's pass is not
the actual route/audio/continuation acceptance result. Preserve the selected
Kaede-vs-Moriya first-match sequence, 3,600 guest-frame cap, action-plus-music
and action-omission pair, fresh-process state load, independent witness,
guest/video/PCM/emulated-time comparisons, both SRAM policies, and private
source-bound receipts.

### Documentation and user-facing contract

**Files:** `README.md`, `docs/first-play.md`, `docs/mvs-media.md`,
`docs/audio-contract.md`, `docs/frontend-continuation.md`, `docs/native-state.md`,
`docs/native-save.md`, `docs/state-inventory.md`, `docs/ownership-and-errors.md`,
`docs/evidence-schema.md`, `docs/rights-inventory.md`.

**Analogs:** use the existing sections in `docs/mvs-media.md` (“Later-revision
Last Blade 2 source map”, “Selected importer resource budget and parser
isolation”); `docs/audio-contract.md` (“Last Blade 2 matched callback window”);
`docs/frontend-continuation.md` (“Frontend operation support matrix”, “What
output comparison establishes”); `docs/native-state.md` (LB2 continuation
profile); and `docs/first-play.md` (the linked step-by-step usage layout).
Keep one current contract per topic, call callback PCM “submitted/generated”
audio, distinguish native durable saves from RetroArch states and replay
streams, and label unproven local-binary/progression outcomes as unknown.
`docs/rights-inventory.md` and the `.planning/.../09-03-CHECKPOINT.md` are
ledger/status artifacts; use their existing table/checkpoint forms rather than
adding implementation claims.

## Shared Patterns

### Input and frontend evidence

**Source:** `tests/libretro/retroarch_smoke.py:5765-5814,1887-1913` and
`src/libretro/libretro_core.c:1318-1362,1523-1591`.

**Apply to:** BSV generation, sampled-mask collection, frontend state commands,
and receipt validation. Bind the exact requested masks to the masks sampled by
the loaded core; use RetroArch's callback outputs and process identity as
independent evidence. Network control and native-only replay do not substitute
for the required actual RetroArch path.

### Identity and atomicity

**Source:** `src/instance.c:2847-3047,4123-4168` and
`src/host/mvs_archive.c:1107-1197,1240-1261`.

**Apply to:** profile admission, ZIP normalization, state restore, and receipt
binding. Validate bounded input and distinct identity fields before replacing
live state; report ambiguity/incompatibility explicitly and retain old MSX
contracts.

### Private evidence and honest result boundaries

**Source:** `tests/libretro/test_lb2_frontend.py:39-75,951-986`,
`docs/evidence-schema.md:9-77`, and `docs/frontend-continuation.md:125-172`.

**Apply to:** route/audio/state receipts, rights records, and public summaries.
Keep ROM/BIOS/state/capture evidence in ignored owner-only roots; publish only
fixed non-sensitive statuses. A generated validator control establishes
validator behavior, not game progression or a successful restore.

## No Analog Found

| File | Role | Data Flow | Reason |
|---|---|---|---|
| `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-03-CHECKPOINT.md` | planning evidence | event-driven/status | Checkpoint is a workflow artifact; use existing checkpoint format and preserve unresolved live acceptance. |

## Metadata

**Analog search scope:** `include/`, `src/`, `tools/mvs/`, `tests/mvs/`,
`tests/libretro/`, `tests/sdk/`, `docs/`, and phase-local planning artifacts.
**Tracked-source gate:** every source analog named above was verified with
`git ls-files`; no ignored capability/runtime mirror or private evidence path
is referenced.
**Pattern extraction date:** 2026-11-08.
