# Phase 12: Last Resort playable route - Research

**Researched:** 2026-12-14
**Domain:** Neo Geo MVS emulation — actual RetroArch bounded route, process-local replay, CPU fault diagnosis, PCM/observation evidence
**Confidence:** MEDIUM-HIGH (harness and CPU facts verified against this checkout; route timing and post-fix behavior are partly assumed)

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Route and acceptance
- Minimal first playable route: bounded boot → attract/title → coin/start →
  in-game with deterministic input that visibly moves the ship and fires, with
  coherent video and representative sound.
- Sound acceptance uses automated PCM/trace evidence: non-silent representative
  audio frames with a firing/music signature from the existing audio trace. No
  human listen is required; the claim is limited to measured audio behavior.

#### CPU/board gaps
- Fix only the missing CPU/board behavior that blocks this bounded route, in
  Phase 12, with focused positive and neighbor tests. — **Reversibility:** costly
  — the fix lands in the owned CPU/board runtime and its test inventory; Phase 14
  then generalizes and regression-tests the full observed set, so a wrong shape
  here is carried forward and re-proved.
- Record every observed first-fault site (component/stage/reason/PC/opcode) for
  Phase 14, whether or not it was fixed here.

#### Host session
- Prepare offline now: discuss, planning, current core build, deterministic
  replay schedule and receipts. — **Reversibility:** reversible — offline
  preparation does not launch a frontend.
- The actual foreground RetroArch video/audio run waits until the user unlocks
  the Mac and confirms it is available. The screen was locked
  (`CGSSessionScreenIsLocked=true`) at discuss time. Do not attempt a foreground
  launch while locked.

### Claude's Discretion
- Sound evidence approach was delegated by the user ("follow ur recs"); the
  chosen approach is automated PCM/trace evidence with no human listen.

### Deferred Ideas (OUT OF SCOPE)
- Clearing the first stage segment for Last Resort — outside the minimal
  first-playable boundary.
- Neo Bomberman playable route — Phase 13.
- Generalized CPU/board coverage and regression inventory — Phase 14.
- Human listen confirmation of recognizable sound — not required; automated
  trace evidence is the chosen claim.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| PLAY-03 | In actual RetroArch, Last Resort advances through a bounded boot/attract/start route to a controllable first playable state with coherent video and representative sound. | §Standard Stack / §Architecture Patterns identify the actual-frontend primitives and process-local input replay; §Current Route State gives the exact blocking fault; §Route Shape and Evidence Plan gives the bounded evidence design. |
</phase_requirements>

## Summary

Phase 12 must do three separable things: (1) close the small remaining CPU gap that blocks the Last Resort route, (2) drive one bounded **actual RetroArch** run through boot → attract/title → coin/start → in-game movement/fire with video and PCM evidence, and (3) leave a deterministic, path-free replay receipt that reproduces the route without a frontend. The repository already contains every primitive needed; the work is extension and repair, not a new framework.

The decisive current fact is that the generic Last Resort bundle is admitted (Phase 11) and the route already reaches the post-start in-game code, then stops on one unimplemented instruction. On this checkout the native route (`mvs_qualify --input-script coin@1,start@600 --active-frames 3600`) reports `start_observed=true` and a first unsupported guest event at **PC `0x9D42`, opcode `0xB088`** after **1600 active frames**. Decoding `0xB088` gives `CMP.L A0,D0` (EA mode 1 = `An`-direct source, size long) — **not** `CMP.L (A0),D0`. The memory-source form is already implemented; the `An`-direct source form is deliberately legal-but-unsupported (`experiments/owned_cpu/SUBSET.md:228`). The commit/README label "`CMP.L (A0),D0`" is a documentation error that will mislead the planner if copied.

Two harness defects were also verified this session and will block the planned evidence if not handled: the Dec 10 `build/owned-release` core **segfaults (exit 139)** when loading the generic v3 bundle, and `tools/mvs/replay_route.py` **segfaults on the first error-level core log** because its ctypes log callback calls `c.string_at()` on a `bytes` format pointer. Both are cheap, bounded repairs.

**Primary recommendation:** Use the native qualifier as the fast CPU feedback loop, implement `CMP.W/L An,Dn` with focused CTest regressions, rebuild an observation-enabled Release core from HEAD, fix `replay_route.py`'s log callback, then add one bounded Last Resort actual-frontend driver built on the existing `retroarch_smoke.py` process-local replay primitives. Gate the foreground run on the user's unlock confirmation and an empty-process/session preflight.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Guest CPU execution / fault classification | Native core (`experiments/owned_cpu/cpu.c`, `src/instance.c`) | — | Instruction semantics and first-fault recording are native, deterministic, and already covered by CTest. |
| Media admission / generic bundle load | Native loader (`src/instance.c`, `src/host/mvs_archive.c`) | Libretro adapter (`src/libretro/libretro_core.c`) | Phase 11 owns admission; the adapter only accepts the v3 generic profile and hands it to `gn_load_mvs_v3`. |
| Deterministic input schedule | Python harness (`tests/libretro/retroarch_smoke.py` `mvs_input_replay_bytes`) | Native `mvs_qualify --frame-inputs` | A BSV1 input-only replay is the process-local path; the native qualifier is the no-frontend path. |
| Actual frontend boot/attract/start | Pinned RetroArch 1.22.2 (macOS arm64) driven by Python | Libretro adapter | Only the real frontend establishes the "actual RetroArch" claim. |
| Video coherence | Python capture/evaluation (`retroarch_smoke.py`, `frontend_replay.py`) | Native renderer | Screenshots must be 320×224 XRGB8888, non-black, and distinct across the route. |
| Representative sound | RetroArch WAV recording + core chip observations | Python predicates (`qualify_local_boot.py`) | PCM is the measured output; chip observation counters give the firing/music signature. |
| Replay receipt | `tools/mvs/replay_route.py` | `frontend_replay.py` | `replay_route` binds core/content/schedule and reports stop/fault/state without a frontend. |

## Standard Stack

No new third-party packages are required. This phase extends the existing C17 core, CMake/CTest build, and Python harness.

### Core

| Component | Version / identity | Purpose | Why standard here |
|-----------|--------------------|---------|-------------------|
| Owned C17 core | this HEAD; `experiments/owned_cpu/cpu.c`, `src/instance.c` | CPU/board execution and fault reporting | Project rule: owned runtime stays C; CTest inventory is the accepted test surface. |
| Libretro adapter | `src/libretro/libretro_core.c` | Loads GNMV v3 generic bundle, maps inputs, emits first-fault log | Already accepts `GN_MVS_PROFILE_GENERIC` and emits the structured fault line. |
| CMake presets | `owned-debug`, `owned-debug-isolated`, `owned-release` (`CMakePresets.json:5-7`) | Build/test | `owned-release` inherits `owned-debug` with `CMAKE_BUILD_TYPE=Release`; `owned-debug-isolated` adds continuation observations. |
| Observation Release build | `build/local-frontend-observations-release` | Actual-frontend evidence core | `FRONTEND_OBSERVATION_PRESET="owned-release"` + `GLUEYNEO_MVS_INPUT_OBSERVATIONS=ON` (`tools/mvs/qualify_local_boot.py:42-50`); required for input/video/audio observation lines. |
| Pinned RetroArch | 1.22.2, `com.libretro.dist.RetroArch` (`tests/libretro/retroarch_smoke.py:38-43`) | Actual frontend | The only gameplay-qualified frontend per project scope. |
| Python harness | `tests/libretro/retroarch_smoke.py`, `tools/mvs/*.py` | Route driving, capture, receipts | Existing bounded route/replay tooling; CONTEXT says extend it, no new framework. |

### Supporting

| Component | Purpose | When to use |
|-----------|---------|-------------|
| `build/phase11/lresort.gnmv` | Generic v3 Last Resort bundle (6.5 MiB + 112) | Actual run and replay content input. Re-import from `local/compat-corpus/lresort.zip` if missing. |
| `local/roms/selected-bios-input.zip` | Validated selected BIOS (sp-s2, sm1, 000-lo) | Only admitted BIOS; the corpus `neogeo.zip` is rejected. |
| `local/qualification/phase08-inputs.json` | `{bios_zip, game_zip, schema_version:1}` MSX manifest | Pattern for a Last Resort private input manifest; do not reuse MSX paths. |
| `local/qualification/phase09/current-*-route-manifest.json` | LB2 strict manifest (schema v13) | Reference for the strict-manifest shape; not directly reusable (LB2-only `selected_media`). |

### Alternatives Considered

| Instead of | Could use | Tradeoff |
|------------|-----------|----------|
| `qualify_local_lb2.py` as base | `qualify_local_boot.py` frontend path | LB2 runner is a complete actual-RetroArch route driver but hard-coded to `mame-lastbld2-id-0243`, LB2 route masks, LB2 pixel signatures and LB2 receipt schemas; boot harness is generic in content route but requires frozen MSX scene/sound contracts. |
| `replay_route.py` for replay | `frontend_replay.py` | `frontend_replay` is a retained-evidence evaluator bound to sampled history/captures and MSX contracts; `replay_route` is the small generic core+content+schedule driver (but needs its log-callback fix). |
| Observation Release core | Plain `build/owned-release` core | Plain Release lacks `GLUEYNEO_MVS_INPUT_OBSERVATIONS`, so no input/video/audio observation trace; it also currently predates the generic loader. |

**Installation:** none. Build commands:
```bash
cmake --preset owned-debug-isolated && cmake --build --preset owned-debug-isolated
# actual-run observation core:
cmake --preset owned-release -B build/local-frontend-observations-release -DGLUEYNEO_MVS_INPUT_OBSERVATIONS=ON
cmake --build build/local-frontend-observations-release --target glueyneo_libretro --parallel 2
```

## Package Legitimacy Audit

No external packages are added or installed by this phase. The work uses the existing C17 core, CMake/CTest, Unity (already vendored), and Python standard library. **No legitimacy gate applies.**

## Architecture Patterns

### System Architecture Diagram

```
Private corpus                    Phase 11 importer                 Generic bundle
local/compat-corpus/lresort.zip ──► mvs_importer --selected ──────► build/phase11/lresort.gnmv
local/roms/selected-bios-input.zip ┘        (GNMV v3, 0x47454e4d, 8 roles)
                                                    │
             ┌──────────────────────────────────────┴──────────────────────────────┐
             ▼                                                                     ▼
  FAST FEEDBACK (no frontend)                                       ACTUAL FRONTEND (gated on unlock)
  mvs_qualify --input-script coin@1,start@600                       RetroArch 1.22.2 + observation Release core
  --active-frames 3600                                              --play-replay input-only.bsv --record wav
             │                                                                     │
             ▼                                                                     ▼
  first fault JSON (PC/opcode/status)                               observations (mvs V/S/P lines)
             │                                                                     │
             ▼                                                                     ├─► screenshots (320×224)
  Fix CPU (CMP.W/L An,Dn) + focused CTest                                         ├─► WAV PCM (48 kHz stereo)
             │                                                                     └─► video/audio predicates
             ▼                                                                     │
  replay_route.py replay --core --content --schedule  ◄──────── same schedule ──────┘
             │
             ▼
  path-free receipt: stop_reason / last_frame / fault_line / final_state_sha256
```

### Recommended Project Structure (existing, extended)

```
experiments/owned_cpu/cpu.c            # implement CMP.W/L An,Dn
tests/owned_cpu/test_semantics.c       # focused positive + neighbor regressions
experiments/owned_cpu/CMakeLists.txt   # register CTest entries
experiments/owned_cpu/SUBSET.md        # update admitted subset
tests/owned_cpu/ORACLE.md              # add oracle row + timing
tools/mvs/replay_route.py              # fix log callback (bytes vs pointer)
tests/libretro/retroarch_smoke.py      # reuse process-local replay/capture primitives
tools/mvs/<existing module>            # add bounded Last Resort route driver (extend, no new framework)
build/phase12/                          # ignored, regenerable private receipts
local/qualification/                    # ignored private route outputs
```

### Pattern 1: Native fast-feedback loop (use this to find/fix CPU gaps)

**What:** Run the admitted bundle through `mvs_qualify` with a deterministic coin/start script and active frames. It reports the first unsupported guest event as bounded JSON, no frontend, no Accessibility.

**When to use:** Every CPU iteration before the single actual run.

**Verified command and result this session:**
```bash
build/owned-debug-isolated/mvs_qualify build/phase11/lresort.gnmv \
  --input-script coin@1,start@600 --active-frames 3600
```
Returns `{"status":"unsupported_guest_event","guest_executed":true,"start_observed":true,... "native_failure":{...,"pc":40258,"opcode":45192,"underlying_status":"owned_cpu_unsupported_opcode"}}` — i.e. PC `0x9D42`, opcode `0xB088`.

### Pattern 2: Process-local deterministic frontend input (no OS Accessibility)

**What:** Generate a BSV1 input-only replay from a mask schedule, launch RetroArch with `--play-replay`, and drive it with owned stdin commands. The smoke module documents this as the pinned RA1.22.2 path.

Source: `tests/libretro/retroarch_smoke.py:7331-7390`.
```python
# Neo Geo bits map to libretro SELECT, START, UP, DOWN, LEFT, RIGHT,
# B, A, Y, X. Other IDs remain explicitly neutral; L3 only enables logs.
bits = {2: 1, 3: 2, 4: 4, 5: 8, 6: 16, 7: 32, 0: 64, 8: 128, 1: 256, 9: 512}
```
Mask meaning: coin=`1`, start=`2`, up=`4`, down=`8`, left=`16`, right=`32`, fire/P1-A=`64`, P1-B=`128`, P1-C=`256`, P1-D=`512`. This is confirmed by the core descriptors (`src/libretro/libretro_core.c:317-337`: Select→Coin1, Start→P1 Start, B→P1 A, A→P1 B, Y→P1 C, X→P1 D).

### Pattern 3: Actual-frontend video/audio/receipt evidence

**What:** `_run_mvs_active_scene_impl` in `retroarch_smoke.py` already:
- writes an isolated RetroArch config (`write_frontend_config`) and isolated system BIOS (`prepare_zip_frontend_inputs`);
- launches with `--play-replay <bsv>` and `--record <wav>`, `--max-frames=8192`;
- parses core observation lines via `MVSObservationCollector`;
- captures screenshots via the owned stdin `SCREENSHOT` command;
- validates PCM via `parse_frontend_audio_capture` / `frontend_audio_evidence_is_valid`;
- cleans up with `refuse_stacked_launch`, `launch_window`, `reap_frontend`, `kill_launched_group`, `install_signal_cleanup`.

**When to use:** The one actual run. Extend this, do not build a new launcher.

### Pattern 4: Deterministic replay receipt

**What:** `tools/mvs/replay_route.py replay --core --content --schedule --output` loads the core via ctypes, replays per-frame masks, and writes a receipt with `core_sha256`, `content_sha256`, `schedule_sha256`, `stop_reason`, `last_frame`, `fault_line`, `final_state_sha256`.

**When to use:** After the actual run, with the same schedule and the same rebuilt core, to provide a path-free, frontend-free reproduction.

### Pattern 5: Focused CPU fix + neighbor tests

**What:** Implement the instruction in `experiments/owned_cpu/cpu.c`, add exhaustive positive + neighbor regressions in `tests/owned_cpu/test_semantics.c`, register a named CTest (`experiments/owned_cpu/CMakeLists.txt:133-180` pattern), update `SUBSET.md`, `ORACLE.md`, `source-manifest.json`, `state-inventory.json`.

**When to use:** The `CMP.W/L An,Dn` gap (and any further gap revealed by rerunning the native loop).

### Anti-Patterns to Avoid

- **Adding a new route framework.** The CONTEXT explicitly says extend existing modules.
- **Launching RetroArch while the session is locked.** `CGSSessionScreenIsLocked=true` blocks foreground input/observation; a launch will produce weak or failed evidence.
- **Using `build/owned-release` as-is.** It segfaults on the generic bundle and lacks observations.
- **Trusting the "`CMP.L (A0),D0`" label.** The opcode is `CMP.L A0,D0`; the memory form already exists.
- **Using OS Accessibility as the primary input path.** Use the process-local BSV replay; reserve OS keys only if no equivalent path exists.
- **Committing private media, paths, or raw receipts.** Keep them under ignored `build/phase12/` and `local/qualification/`; emit path-free receipts.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Driving RetroArch with deterministic input | New input injector | `retroarch_smoke.mvs_input_replay_bytes` + `--play-replay` / `PLAY_REPLAY_SLOT 0` | Pinned RA1.22.2 format, bootstrap mapping, dense-observation ranges already solved. |
| Actual frontend launch/config/cleanup | New launcher | `write_frontend_config`, `prepare_zip_frontend_inputs`, `launch_window`, `reap_frontend`, `kill_launched_group` | Handles isolated core/info/BIOS dirs, no-focus rules, process-group cleanup, stacked-launch refusal. |
| Video capture/validation | New PNG parser | `request_active_scene_screenshot`, `decode_png`, `_active_png_framing_is_valid`, `frontend_replay._capture_rgb` | 320×224 XRGB8888 framing and hash-bound capture already validated. |
| Audio capture/validation | New WAV parser | `--record` + `parse_frontend_audio_capture` + `frontend_audio_evidence_is_valid` + `_sound_pcm_features` | Handles RA1.22.2 padded-56 WAV, 48 kHz stereo, per-frame sample counts, RMS/peak/nonzero. |
| CPU instruction semantics | Ad-hoc decode | Owned CPU implementation + ORACLE/PRM citations + MAME differential | Project rule: cite UM/PRM tables and pinned MAME; keep neighbors fail-closed. |
| Receipt binding | Hand-written hashes | Existing receipt schemas / `replay_binding` / `replay_route` receipt | Path-free, identity-bound, fail-closed. |

**Key insight:** The hard problems (pinned RetroArch replay format, observation parsing, WAV framing, process cleanup) are already solved in `retroarch_smoke.py`. The phase's novelty is one CPU form, one small route schedule, and one evidence assembly.

## Runtime State Inventory

Not applicable — this is not a rename/refactor/migration phase. No stored keys, service config, OS registrations, or build artifacts carry a renamed identifier. The only runtime state concern is the host session lock and the set of owned RetroArch processes, covered in §Environment Availability and §Common Pitfalls.

## Common Pitfalls

### Pitfall 1: Stale release core cannot load the generic bundle
**What goes wrong:** `build/owned-release/glueyneo_libretro.dylib` (Dec 10 21:52) predates the generic loader (commit `0c4e968f`, Dec 10 23:48) and the CPU fixes (Dec 10 23:53 / Dec 11 07:29). A bounded replay against it **exits 139 (SIGSEGV)** on `build/phase11/lresort.gnmv`.
**Why it happens:** The old loader parses the v3 generic manifest as an unsupported/legacy shape.
**How to avoid:** Rebuild the observation-enabled Release core from HEAD before any actual run.
**Warning signs:** Empty replay output, exit 139, no `glueyneo: MVS bundle loaded` line.

### Pitfall 2: `replay_route.py` segfaults on the first fault log
**What goes wrong:** The deterministic replay crashes (exit 139) exactly when the core emits an error-level log (the first fault), so `fault_line` is never recorded.
**Why it happens:** `log_t = CFUNCTYPE(None, c_int, c_char_p, c_void_p)` delivers `fmt` as a Python `bytes`; the callback then calls `c.string_at(fmt)` (`tools/mvs/replay_route.py:251`). `ctypes.string_at(b"%s\n")` segfaults (verified).
**How to avoid:** Treat `fmt` as bytes directly (compare it, do not `string_at` it); keep `argument` as the pointer for `string_at`. Add a focused test with a synthetic error-level callback.
**Warning signs:** A route that reaches a known fault but produces no receipt; faulthandler shows `string_at → SIGSEGV` under `log_mvs_outcome`.

### Pitfall 3: Mislabeling the blocking opcode
**What goes wrong:** Planning "implement `CMP.L (An),Dn`" when the fault is `CMP.L An,Dn`.
**Why it happens:** The Dec 11 README and commit message call `0xB088` "`CMP.L (A0),D0`". `0xB088` decodes as EA mode 1 (`An` direct), `CMP.L A0,D0`; the memory form is `0xB090` and is already implemented.
**How to avoid:** Implement the `An`-direct source form (`CMP.W/L An,Dn`); keep `(An)`/other memory forms as they are.
**Warning signs:** A test that passes but the route still faults at `0xB088`.

### Pitfall 4: Plain `owned-release` lacks observations
**What goes wrong:** The actual run produces no `mvs V/S/P` observation lines, so input/frame binding and the audio trace cannot be validated.
**Why it happens:** `GLUEYNEO_MVS_INPUT_OBSERVATIONS` is OFF by default (`CMakeLists.txt:91`); the frontend acceptance path uses `build/local-frontend-observations-release` with it ON (`qualify_local_boot.py:42-50`).
**How to avoid:** Build and use the observation-enabled Release core for the actual run; use plain Release only for the final deterministic replay if observations are not needed.

### Pitfall 5: MSX/LB2 contract hard-coding
**What goes wrong:** Reusing `--active-scene frontend` with the MSX scene/sound contracts, or the LB2 manifest, fails identity checks or validates the wrong pixels.
**Why it happens:** The boot harness pins `local/qualification/phase06-contract.json` and `phase07-sound-contract.json`; the LB2 manifest requires `selected_media == "mame-lastbld2-id-0243"`.
**How to avoid:** Add Last Resort-specific route parameters (bundle, schedule, capture frames, sound windows) rather than reusing MSX/LB2 contracts.

### Pitfall 6: Foreground launch while locked
**What goes wrong:** RetroArch launches without focus/input authority or produces unusable screenshots.
**Why it happens:** `screen_locked=true` (recorded at discuss time; `local/qualification/phase09/omission-diagnostic-*/session-correct-key.json` shows `{"on_console": true, "screen_locked": true, "session_available": true}`).
**How to avoid:** Refuse to launch until the user confirms unlock; re-check session and empty owned-process set immediately before launch.

### Pitfall 7: Stacked or leaked RetroArch instances
**What goes wrong:** A previous run's instance interferes with the new run's screenshots/audio/process guard.
**Why it happens:** The project has a standing rule to clean up leftover RetroArch processes and never stack instances.
**How to avoid:** Use `refuse_stacked_launch`, record child PID, reap/kill the owned group, verify the owned set is empty.

### Pitfall 8: Wrong BIOS/media
**What goes wrong:** Import or load fails with `board zoom lookup does not match the required MVS data`.
**Why it happens:** `local/compat-corpus/neogeo.zip` carries a 64 KiB `000-lo.lo` and non-matching `sm1.sm1`.
**How to avoid:** Use `local/roms/selected-bios-input.zip` (or the mirrored `local/selected-next/`); do not re-admit the corpus BIOS.

### Pitfall 9: Exceeding the active-frame bound
**What goes wrong:** The route cannot reach in-game within the fixed cap.
**Why it happens:** `MAX_ACTIVE_FRAMES = 3600` (`tools/mvs/qualify_local_boot.py:34`); LB2 uses `MAX_GUEST_FRAMES = 3600` / `MAX_FRONTEND_FRAMES = 3660` (`qualify_local_lb2.py:38-39`).
**How to avoid:** Keep the coin/start schedule early (coin@1, start@600), and keep the in-game movement/fire window inside the existing cap. Do not raise the cap silently.

## Code Examples

### Native fast-feedback route (verified this session)
```bash
build/owned-debug-isolated/mvs_qualify build/phase11/lresort.gnmv \
  --input-script coin@1,start@600 --active-frames 3600
# => status unsupported_guest_event, start_observed true,
#    pc 0x9D42 (40258), opcode 0xB088 (45192),
#    underlying_status owned_cpu_unsupported_opcode, active_frames_completed 1600
```

### Deterministic replay (after fixing the log callback and rebuilding)
```bash
python3 tools/mvs/replay_route.py replay \
  --core build/local-frontend-observations-release/glueyneo_libretro.dylib \
  --content build/phase11/lresort.gnmv \
  --schedule local/qualification/phase12/lresort-route.json \
  --output local/qualification/phase12/lresort-replay.json
```

### Input mask schedule shape (BSV masks, one entry per frame)
```python
masks = [0] * 3600
masks[0:8]   = [1] * 8          # coin (SELECT)
masks[599:607] = [2] * 8        # start (START)
# in-game movement + fire, e.g. right (0x20) and P1-A (0x40)
for i in range(900, 1800, 40):
    masks[i:i+10] = [0x20 | 0x40] * 10
```

### Fault line the adapter emits (exact format string)
`src/libretro/libretro_core.c:501-512`:
```c
"glueyneo: MVS first fault: valid=%u component=%u stage=%u"
" reason=%u site=%u cause=%u status=%u pc_valid=%u pc=%08" PRIx32
" opcode_valid=%u opcode=%04" PRIx16
" bus_valid=%u bus_operation=%u bus_width=%u bus_address=%08" PRIx32
```

### `CMP.W/L An,Dn` semantics to implement
- Encoding: `0xB048` = `CMP.W A0,D0`; `0xB088` = `CMP.L A0,D0` (destination Dn in bits 11-9, EA mode 1, source An in bits 2-0).
- Operation: `Dn - An` at the selected width (word source sign-extends to 32 bits for the comparison); sets N/Z/V/C, preserves X and both operands.
- Timing: UM Rev. 9.1 Table 8-4 `CMP <ea>,Dn`: word `4(1/0)`, long `6(1/0)`; EA mode `An` adds no clocks and performs no memory access.
- Neighbors: `CMP.B An,Dn` is invalid; other unimplemented CMP source forms stay fail-closed.
- Source citation: `experiments/owned_cpu/SUBSET.md:228` — "PRM §4 CMP p. 4-76 also permits An-direct sources for word/long, but those forms are legal and still unsupported by this owned subset; byte An-direct is invalid."

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| MSX/LB2 exact-size-only media | Additive `GN_MVS_PROFILE_GENERIC` (`0x47454e4d`), v3-only | Phase 11, 2026-12-14 | Last Resort/Neo Bomberman/The Last Blade bundles admitted; MSX/LB2 controls unchanged. |
| CPU gaps fixed ad hoc per route | Focused form + neighbor tests + ORACLE/SUBSET/source-manifest updates | Phase 09 onward | Each route-blocking form is bounded and re-proved in Phase 14. |
| OS keyboard input for routes | Process-local BSV1 replay (`--play-replay` / `PLAY_REPLAY_SLOT 0`) | Phase 09 | Deterministic, no Accessibility; matches CONTEXT input decision. |
| Plain release core for actual runs | Observation-enabled Release core (`GLUEYNEO_MVS_INPUT_OBSERVATIONS=ON`) | Phase 08/09 | Input/video/audio trace available for evidence binding. |

**Deprecated/outdated:**
- `build/owned-release` as an actual-run core: predates the generic loader and CPU fixes; segfaults on the generic bundle.
- The "`CMP.L (A0),D0`" label in the Dec 11 broad-MVS README/commit: incorrect decode; the blocker is `CMP.L A0,D0`.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Implementing `CMP.W/L An,Dn` is sufficient to move the route past PC `0x9D42`; the next fault may be later. | State of the Art / Route Shape | The plan must be iterative: rerun the native loop after each fix and record each first-fault site; a single fix may not reach in-game movement/fire. |
| A2 | The exact in-game movement/fire schedule (coin@1, start@600, right/fire after ~frame 900) will produce visible ship movement and firing within 3600 frames. | Code Examples / Route Shape | If the game requires different timing/inputs, the route may not demonstrate movement/fire within the cap; tune the schedule against actual captures. |
| A3 | A WAV captured during the in-game window will contain non-silent representative audio with a firing/music signature detectable by PCM features + chip counters. | Architecture Patterns / Evidence | If the in-game window is silent or the signature is weak, the sound claim needs a different window or a stronger predicate. |
| A4 | Rebuilding the observation-enabled Release core from HEAD succeeds and loads the generic bundle (the debug-isolated core already does). | Standard Stack / Pitfalls | If the Release build fails or behaves differently, the actual run is blocked; fall back to the debug-isolated core for development and investigate the Release difference. |
| A5 | The user will unlock the Mac and confirm availability before the foreground run; the plan must not assume a launch can happen offline. | Host session | The actual run cannot proceed; only offline prep and the deterministic replay can complete. |
| A6 | The `mvs_qualify` native route and the libretro adapter share the same guest fault (same native API), so the native first fault predicts the frontend fault. | Pattern 1 / Pitfall 3 | If the adapter path diverges, the actual run may fault elsewhere; verify with the observation core's first-fault log. |

## Open Questions

1. **How many CPU gaps remain after `CMP.W/L An,Dn`?**
   - What we know: the route reaches 1600 active frames post-start and stops on one form.
   - What's unclear: whether the next first fault is another CMP form, a board behavior, or gameplay logic.
   - Recommendation: treat the CPU work as a bounded loop (fix → rerun native → record first fault) and stop when the route reaches in-game movement/fire or the cap is hit; record every site for Phase 14.

2. **Which harness should own the Last Resort actual route?**
   - What we know: `retroarch_smoke.py` has the primitives; `qualify_local_boot.py` is MSX-contract-bound; `qualify_local_lb2.py` is LB2-bound.
   - What's unclear: whether to add a Last Resort mode to `qualify_local_boot.py` (reusing its frontend orchestration) or a thin new entry point that calls `retroarch_smoke._run_mvs_active_scene_impl`.
   - Recommendation: add a bounded Last Resort driver that reuses `retroarch_smoke` primitives and stays in the existing modules; do not clone the LB2 runner's 11k-line LB2-specific logic.

3. **What is the minimum "coherent video" predicate for Last Resort?**
   - What we know: captures are 320×224 XRGB8888; MSX uses actor/projectile/scroll tracking.
   - What's unclear: whether Last Resort needs semantic pixel predicates or a simpler non-black/distinct-frames + movement check.
   - Recommendation: use a bounded predicate set: non-black attract/title frame, distinct in-game frames, and a measurable position change between two in-game captures after a Right input; avoid building an MSX-style actor tracker unless needed.

4. **Where does the session-lock probe live?**
   - What we know: the historical `session-correct-key.json` shows `on_console/screen_locked/session_available`; the probe was ad-hoc Swift, not a tracked tool.
   - What's unclear: whether a tracked probe exists to reuse.
   - Recommendation: add a tiny bounded read-only session probe (or rely on user confirmation + empty-process check) and refuse to launch while locked.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|-------------|-----------|---------|----------|
| macOS arm64 | Pinned RetroArch target | ✓ | Darwin 25.6.0 | — |
| CMake / Ninja | Build | ✓ | (presets exist) | — |
| Python 3 | Harness | ✓ | 3.15.2 (uv) | — |
| Pinned RetroArch | Actual run | ✓ (assumed installed) | 1.22.2 | Blocked without it |
| `build/phase11/lresort.gnmv` | Content | ✓ | generic v3, 6,815,856 bytes | Re-import from private corpus |
| `local/roms/selected-bios-input.zip` | BIOS | ✓ (assumed present) | validated selected BIOS | Blocked |
| Observation Release core | Actual evidence | ✗ stale (Nov 11) | needs rebuild | Debug-isolated for dev |
| Plain `owned-release` core | Replay | ✗ stale (Dec 10) | segfaults on generic bundle | Rebuild |
| Unlocked foreground session | Actual run | ✗ (locked at discuss time) | — | Offline prep + replay only |

**Missing dependencies with no fallback:** unlocked foreground session for the actual run (user-gated).
**Missing dependencies with fallback:** current observation Release core and plain Release core (rebuild from HEAD); debug-isolated core works for development.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | CTest + Unity (C); pytest (Python) |
| Config file | `CMakePresets.json`; `.planning/config.json` |
| Quick run command | `ctest --preset owned-debug-isolated -R '^(owned_cpu_|mvs_generic_profile_contract\|mvs_media_contract)' --output-on-failure --no-tests=error` |
| Full suite command | `ctest --preset owned-debug-isolated` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| PLAY-03 | `CMP.W/L An,Dn` semantics (flags, operands, timing, neighbors) | unit | `ctest --preset owned-debug-isolated -R '^owned_cpu_cmp_.*an' --output-on-failure` | ❌ Wave 0 (add to `tests/owned_cpu/test_semantics.c` + `experiments/owned_cpu/CMakeLists.txt`) |
| PLAY-03 | Native route clears the fault and advances past `0x9D42` | integration | `build/owned-debug-isolated/mvs_qualify build/phase11/lresort.gnmv --input-script coin@1,start@600 --active-frames 3600` | ✅ exists (private media required) |
| PLAY-03 | `replay_route.py` reports a fault instead of crashing | unit | synthetic error-level log callback test (add) | ❌ Wave 0 |
| PLAY-03 | Actual RetroArch route reaches in-game with video + PCM | actual/manual-gated | private Last Resort route driver (add) | ❌ Wave 0 (gated on unlock) |
| PLAY-03 | Generic bundle loads in the rebuilt observation Release core | integration | `replay_route.py replay` with a short schedule | ✅ after rebuild |

### Sampling Rate
- **Per task commit:** focused CTest for the changed CPU form + the native route.
- **Per wave merge:** `ctest --preset owned-debug-isolated` (full suite).
- **Phase gate:** full suite green plus the actual-run receipt; preserve the failed runs.

### Wave 0 Gaps
- [ ] `tests/owned_cpu/test_semantics.c` — `CMP.W/L An,Dn` positive + neighbor tests.
- [ ] `experiments/owned_cpu/CMakeLists.txt` — named CTest entries for the new form.
- [ ] `experiments/owned_cpu/SUBSET.md`, `tests/owned_cpu/ORACLE.md`, `source-manifest.json`, `state-inventory.json` — subset/oracle/inventory updates.
- [ ] `tools/mvs/replay_route.py` — log-callback fix + focused regression.
- [ ] Last Resort actual-route driver + private manifest + schedule.
- [ ] Rebuild `build/local-frontend-observations-release` and `build/owned-release` from HEAD.

## Security Domain

`security_enforcement` is enabled (`security_asvs_level: 1`; `.planning/config.json:48-50`).

### Applicable ASVS Categories
| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | — |
| V3 Session Management | no | — |
| V4 Access Control | no | — |
| V5 Input Validation | yes | Bounded manifests, BSV/schedule parsers, PNG/WAV parsers, path confinement to ignored dirs |
| V6 Cryptography | no | — (SHA-256 used only for identity binding, not secrets) |

### Known Threat Patterns for this stack
| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Path traversal / private path leak in receipts | Information Disclosure | Path-free receipts; reject symlinks/absolute paths; ignored dirs only. |
| Malformed BSV/schedule/PNG/WAV causing host crash | Tampering / DoS | Bounded parsers; `_require` fail-closed; reject over-limit inputs. |
| Unbounded frontend/guest execution | DoS | `--max-frames`, `MAX_ACTIVE_FRAMES`, wall-clock deadlines, process-group cleanup. |
| Private media/BIOS committed or published | Information Disclosure / legal | Keep under `local/` and `build/phase12/`; never commit; rights inventory. |
| Stacked/unowned frontend process interference | Tampering | `refuse_stacked_launch`, owned PID, reap/kill group, empty-set preflight. |

## Sources

### Primary (HIGH confidence)
- `src/libretro/libretro_core.c:957-977, 317-337, 501-512` — generic profile acceptance, input descriptors, first-fault format.
- `experiments/owned_cpu/cpu.c:365-370, 479-484` — data-alterable EA predicate and CMP memory-source width resolver.
- `experiments/owned_cpu/SUBSET.md:228-229` — CMP direct-register and memory-source admitted forms; An-direct legal-but-unsupported.
- `tests/owned_cpu/test_semantics.c:29444-29510` — CMP.L Dm,Dn regression and timing.
- `tests/libretro/retroarch_smoke.py:7331-7390` — process-local BSV1 input replay and mask mapping.
- `tools/mvs/qualify_local_boot.py:34-50` — active-frame bound and observation Release build profile.
- `tools/mvs/qualify_local_lb2.py:37-39, 52, 88, 190, 2155-2163` — LB2 constants and strict manifest schema.
- `docs/mvs-media.md:232-315, 1800-1846` — generic profile role sizes/manifests and attract/start predicate.
- Empirical native probe: `build/owned-debug-isolated/mvs_qualify ...` → PC `0x9D42`, opcode `0xB088`, 1600 active frames.
- Empirical replay probe: `build/owned-release` on generic bundle → exit 139; debug-isolated → 1200 frames clean; 2280 clean / 2290 SIGSEGV in the log callback.

### Secondary (MEDIUM confidence)
- Phase 11 summary (`11-01-SUMMARY.md`) — generic bundle provenance and private import receipt.
- `local/qualification/broad-mvs-2026-12-11/README.md` — Dec 11 route receipts (note the mislabel).

### Tertiary (LOW confidence)
- Exact Last Resort in-game schedule/timing and post-fix fault sequence (assumed; must be measured).

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — existing tools/builds verified in this checkout.
- Architecture: HIGH — harness primitives and hard-coding verified by reading the source.
- Pitfalls: HIGH — stale-core segfault and replay log-callback segfault reproduced this session.
- Route timing / post-fix behavior: LOW-MEDIUM — one fault measured; the rest is iterative and must be measured.

**Research date:** 2026-12-14
**Valid until:** ~2027-01-13 for the harness/CPU facts (stable); re-verify route timing and core rebuild after each source change.
