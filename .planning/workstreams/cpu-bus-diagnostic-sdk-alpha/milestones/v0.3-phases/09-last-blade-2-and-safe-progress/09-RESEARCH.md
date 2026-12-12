# Phase 09: Last Blade 2 and Safe Progress - Research

**Researched:** 2026-11-08
**Domain:** Neo Geo profile admission, deterministic gameplay, RetroArch continuation
**Confidence:** MEDIUM

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

The user selected all proposed discussion areas and explicitly requested specialist fan-out, adversarial comparison, and application of a coherent recommendation. The decisions below are delegated recommendations, not verbatim user answers.

#### Bounded P1 match route

- **D9-01:** Use a deterministic route through title/start, character selection, and the first active match. Exercise P1 movement, at least one attack, and clean input release; stop after a controlled first exchange. A KO, round result, or full-game completion is not required. Pick a fixed P1 character, opponent, and input sequence during research/planning for repeatability; do not imply roster or stage coverage.

#### Representative match sound

- **D9-02:** The bounded actual-RetroArch route should capture sustained in-match music plus at least one P1-triggered action or impact sound. A matched route that omits the action should help distinguish the action sound from the evolving music bed. Treat PCM delivered to RetroArch's audio callback as evidence of generated/submitted core audio; it does not prove physical playback, listener perception, all effects, or full sample-bank coverage.

#### Fresh-process progress

- **D9-03:** Capture one state in the first active match after a short controlled P1 sequence, with input neutral and a completed-frame boundary. Exit and relaunch the same pinned RetroArch/core with the same content, firmware, and configuration; restore through RetroArch and replay a fixed input suffix. Compare the restored guest and subsequent guest, video, audio callback PCM, and emulated-time behavior against an independent witness. Preserve the existing historical-SRAM and preserve-current-SRAM policies as separate outcomes; disable periodic autosave during state operations. This is continuation evidence, not crash durability or the game's own save-game feature.

#### Media identity and compatibility

- **D9-04:** Keep the supported Last Blade 2 target to the selected, explicitly identified revision. Accept verified renamed members and unambiguous extra revisions as required by LOAD-02. A merged archive is unambiguous only when pinned member identity yields one complete normalized target image; reject competing complete images and conflicting role candidates explicitly. Do not choose by ZIP order or archive basename, and do not add a general revision catalogue or selection UI.
- **D9-05:** Keep title/board, normalized media, configuration, state, replay, durable-save, and public ABI identities distinct. Reject a wrong-game or incompatible restore without mutating the live machine. Preserve valid older snapshots and existing MSX/GNFX/GNMV routes under their current contracts; never relabel old state or disable serialization to conceal a gap.

#### Offline sequencing while actual frontend access is deferred

- **D9-06 (2026-11-07):** Complete useful offline work without restarting the computer or terminal or repeating the unchanged keyboard-event preflight. Record Plan 09-03's already-finished implementation, generated controls, builds/tests and review as offline plan completion only; FRONT-04 and Phase 09 remain incomplete. Execute Plan 09-04 as offline documentation, privacy and source-bound receipt-validator work using generated clean/known-bad evidence only. Put refreshed current-source Task-01 route/audio, actual fresh-process continuation and both SRAM policies in separately named Plan 09-05 after the user explicitly resumes live acceptance and keyboard-event plus display/input access are available. Preserve every actual criterion, failed/stale receipt, Phase 08 GUIHOLD and Phase 10's dependency on both phases. Use the executor's explicit offline wave filter; never fall through to live checks from offline completion. The approximate 1–2 week wait is a reminder, not a timer, polling loop, recurring retry or permission renewal. Keep the host-pacing seed unstarted and outside the active milestone unless separately scoped and approved.

- **D9-07 (2026-11-08):** For the remaining frontend qualification, prefer deterministic simulated game controls and process-local commands wherever they preserve the behavior being claimed. Keep the actual pinned RetroArch process, content/BIOS route, state-file save/load across distinct processes, both SRAM policies, independent continuation witness, and guest/video/audio callback/emulated-time comparisons. Do not replace `FRONT-04` with a native core-only run, generated receipt, or optional Metal Slug X feedback. Research and prove a simulated input path through the actual RetroArch/core route before choosing its mechanism; existing core-side sampled replay does not by itself prove that RetroArch received the same controls. Reuse process-local RetroArch stdin commands for supported state operations. Do not make OS Accessibility permission changes or foreground focus part of the routine route when a simulated path preserves the claim. If no equivalent input path can be established, state the exact evidence that needs one bounded manual action and ask before requiring it. This supersedes D9-06 and Plan 09-05's keyboard-event/display-access prerequisite only where that prerequisite exists to inject gameplay controls; D9-06's no-retry and phase-boundary rules remain. This decision does not itself pass the input route or authorize a new phase.

### the agent's Discretion

- Research and planning choose the repeatable fighter/opponent, P1 actions, frame/cycle bounds, and output thresholds that demonstrate D9-01 and D9-02. Keep the acceptance oracle semantic and bounded; no every-fighter/stage, round-win, or physical-audibility claim is implied.
- Research the exact selected media metadata, profile extents, bus/protection behavior, sound path, and existing API/state seams before implementation. Pinned MAME/FBNeo metadata is a layout/reference-emulator oracle, not proof of supplied bytes or original hardware behavior.
- The current shared archive parser and native APIs are MSX-shaped. Prefer the existing C host-side parser and concrete profile-specific bounds; keep ZIP, BIOS, filesystem, and frontend dependencies outside the deterministic core. Preserve checked ownership, candidate atomicity, old profile behavior, and the small dependency tree. Add no dependency or public ABI/state-format break without evidence that the current contracts cannot express the profile.
- The exact private Last Blade 2 payload remains unverified. Validate it only in the authorized implementation workflow; keep commercial media, BIOS, saves, and derived captures outside Git and public CI.

### Deferred Ideas (OUT OF SCOPE)

- A KO/round-result requirement, full-game completion, every fighter or stage, P2 play, and a general multi-revision game catalogue remain outside this bounded route.
- Physical-audibility claims, original-silicon fidelity, broad platform qualification, a new durable-save system, and generalized save migration remain outside this phase.
- Optional Metal Slug X manual feedback remains separate from Last Blade 2 `FRONT-04`; it cannot substitute for the Last Blade 2 fresh-process evidence.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| LOAD-02 | A player can use the selected Metal Slug X and Last Blade 2 ZIP layouts, including verified renamed members and unambiguous extra revisions in merged archives, without renaming or rebuilding those archives. | Pinned MAME/FBNeo member manifest, exact role transforms, normalization/candidate-identity seams, explicit merged-archive bounds and ambiguity rules. |
| PLAY-02 | A player can use the admitted Last Blade 2 set in actual RetroArch, advance through title/start and character selection into an active match, and use P1 movement and attacks with coherent video and representative sound. | Bounded route and callback-PCM oracle; profile bus/timing and YM2610 considerations; actual RetroArch evidence remains for implementation. |
| FRONT-04 | A Last Blade 2 player can save and restore a supported game position through actual RetroArch, including a fresh process, with subsequent guest/video/audio/time behavior matching the declared continuation policy. | Existing state/SRAM contracts, state identity seams, fresh-process witness structure and per-channel comparisons. |
| STATE-05 | A host can identify the newly admitted board/media/configuration and its separate state, replay, save and ABI compatibility, reject incompatible restoration without mutation, and retain the accepted existing-profile loading and progress contracts. | Profile/config/media hashing and compatibility barriers; per-instance candidate commit; old profile snapshots and public identity should remain fixed. |
</phase_requirements>

## Summary

Pin Last Blade 2 to MAME's later MVS/AES revision (`lastbld2`, ID-0243/NGM-2430/NGH-2430), then implement it as an explicit profile alongside MSX. MAME and FBNeo at the cited commits agree on the 14 game-member names, lengths, CRCs, and interleave/loading layout; that establishes a reference manifest, not the identity or legality of any private supplied archive. The normalized role payload totals 70 MiB including the shared BIOS/audio BIOS/Y-zoom roles, with 112 bytes of GNMV framing. [CITED: MAME `neogeo.cpp` pinned `lastbld2` ROM definition](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L8452-L8474) [CITED: FBNeo pinned driver definition](https://github.com/finalburnneo/FBNeo/blob/14b0051398ff173f73ba0dba304c55db68f17582/src/burn/drv/neogeo/d_neogeo.cpp#L7318-L7352)

The host importer, native media validation, Libretro frontend, protection path, and state encoder contain MSX-specific assumptions. Planning introduces an explicit LB2 profile contract and preserves atomic candidate loading, old profile behavior and existing state/save/ABI identities. Choose a finite 134 MiB selected-archive expanded-input target and 1,920 candidate-comparison target for the known MSX+LB2+shared-role union while preserving current 96 MiB/archive, 128 MiB combined ZIP input, 8 MiB/member and finite entry limits. These caps require boundary/allocation evidence; they are not verified implementation capacities or measured RSS. The pair/action/ceiling targets are fixed below and candidate audio thresholds remain execution-gated.

The current reference metadata supports normal Neo Geo banking and YM2610 sound; MAME's `MSLUGX`-specific protection handler is not registered for LB2. It does not establish original-hardware truth or exact physical output. Actual RetroArch gameplay and fresh-process state evidence belong to the authorized execution step. The Phase 08 owner stop remains in force: do not run a Phase 08 campaign or treat its incomplete/failed work as Phase 09 acceptance.

**Primary recommendation:** Add a separate, bounded LB2 media/profile path driven by the pinned role manifest; prove the first controlled match, callback PCM with a matched action-free control, and restore continuation in independent RetroArch processes while keeping all private media outside Git/public CI.

For D9-07, use an input-only BSV replay through the real RetroArch process and its Libretro input-state callback. Extend the existing producer to represent both RetroPad user ports; the current active-scene helper is P1-only and the LB2 selector schedule uses coin 2 and P2 character confirmation (P2 match play remains out of scope). Verify each sampled input against the replay schedule and retain the title, selector, active-match, audio, state-file, witness, and both SRAM-policy checks. Keep `SAVE_STATE`/`LOAD_STATE` on the existing per-process stdin command pipe. Stop gameplay replay at the neutral state boundary; after the fresh importer loads the state, start a separate fixed BSV suffix through RetroArch's replay command path so replay transport stays a separate identity from the saved machine state. RetroArch's source indicates that state loading can stop a replay if no replay block is present, so do not assume a replay continues across state load. The source route and command path are supported upstream, but this checkout's actual pinned binary and foreground-free progression remain unproved until authorized execution.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| ZIP identity, normalization and bounds | Host importer | Native media API | Archive parsing remains host-side; core receives validated normalized roles. |
| LB2 board, bus, protection and guest time | Native core | — | Deterministic instance state owns emulated behavior and timing. |
| Video/audio submission | Libretro frontend | Native core | Core generates deterministic output; frontend submits frames and PCM to RetroArch. |
| State and compatibility identity | Native core | Libretro state transport | Core encodes game/config/state identities; frontend transports bytes to/from a caller. |
| Fresh-process route oracle | Test/qualification harness | RetroArch | Independent run orchestration and output comparison are outside the emulated core. |

## D9-07: Simulated Input Through Actual RetroArch

**Recommendation:** Drive game controls with RetroArch's BSV playback, not the native-only `frontend_replay` witness. RetroArch's pinned source accepts a replay file at launch and routes replayed port/device/button queries through its input driver before the core's `retro_input_state` callback. This preserves the required actual frontend/core/content/BIOS path and gives the observer a direct sample point for checking that the scheduled inputs reached the core. [CITED: RetroArch v1.22.2 `retroarch.c`, `input/input_driver.c`, and `input/bsv/bsvmovie.c`](https://github.com/libretro/RetroArch/tree/v1.22.2)

The repository already has the key building block: `mvs_input_replay_bytes()` creates an input-only BSV1 stream and the actual active-scene launcher passes it with `--play-replay`, then compares all observed callback masks with the requested replay masks. Source quotes: `struct.pack("<10I", 0x42535632, 1, 0, 0, 0, 0, 0, 0, 0, 0)`, `any(type(mask) is not int or not 0 <= mask <= 1023 for mask in masks)`, and `struct.pack("<BBBBHh", 0, 1, 0, 0, identifier, value)`; launch uses `command.extend(("--play-replay", str(replay_path)))`. [VERIFIED: `tests/libretro/retroarch_smoke.py:5765-5814,6143-6178,6328-6336`]

That helper is currently single-port. The LB2 selector schedule requires port-1 input as well as P1, and the helper only encodes port 0. Source quotes: `SELECTOR_MASKS = (1, 0, 2, 0, 0x40, 0, 0x400, 0, 0x800, 0,` / `                  0x10000, 0, 0x40, 0)`; and the input contract defines `#define GN_MVS_INPUT_COIN2 UINT32_C(0x00000400)`, `#define GN_MVS_INPUT_P2_START UINT32_C(0x00000800)`, and `#define GN_MVS_INPUT_P2_A UINT32_C(0x00010000)`. [VERIFIED: `tools/mvs/qualify_local_lb2.py:75-81`; `include/glueyneo/glueyneo.h:42-51`]

### Narrow implementation and evidence route

1. Extend the generated BSV schedule to encode port 0 and port 1 separately, preserving the existing P1 mapping, neutral bootstrap, and finite replay horizon. Include the fixed title/credit/start, opponent selection, P1 movement/action/release route, and neutral capture boundary; reject any run where actual sampled callbacks differ from the schedule. Do not pass game controls through `frontend_replay` alone.
2. Run that schedule in the ordinary pinned RetroArch launch with the selected content and BIOS. Keep semantic route checks, actual frontend video/audio callbacks, active-match audio action/omission comparison, and source-bound private receipts. The BSV file is only an input transport; it does not stand in for actual loading, visible route progression, or frontend output.
3. Use the existing private stdin command pipe for frontend state operations. The route already enables `stdin_cmd_enable` while disabling `network_cmd_enable`, and the command sender writes newline-terminated messages to the owned process. Source quotes: `'stdin_cmd_enable = "true"'`, `'network_cmd_enable = "false"'`, and `"SAVE_STATE", "LOAD_STATE"`. [VERIFIED: `tests/libretro/retroarch_smoke.py:119-123,1887-1913,5281-5285`]
4. At the completed-frame, neutral capture checkpoint, stop input replay with `HALT_REPLAY` before saving. In the fresh importer, load the actual state file first, then start a separate bounded suffix with `PLAY_REPLAY_SLOT` and verify its sampled masks. Extend the explicit command allowlist only for these replay lifecycle commands. This avoids assuming replay continues after loading a state file without replay metadata. RetroArch documents `HALT_REPLAY`/`PLAY_REPLAY_SLOT` and says BSV support is required; its pinned save/load source captures replay state only when replay is active and can stop playback when a state has no replay block. [CITED: [Network Control Interface](https://docs.libretro.com/development/retroarch/network-control-interface/); RetroArch v1.22.2 [`task_save.c`](https://github.com/libretro/RetroArch/blob/v1.22.2/tasks/task_save.c)]
5. Keep both separate fresh-process SRAM-policy runs with `autosave_interval=0`; compare restored guest, raw callback video, callback PCM/audio counts and emulated time to the independent reset-prefix witness. The input replay does not reduce or replace any D9-03/FRONT-04 comparison.

### Process-local control alternatives

| Mechanism | Evidence and limitation | Recommendation |
|---|---|---|
| RetroArch BSV playback (`--play-replay` / replay command) | Pinned source sends replayed controller state through RetroArch's own input driver and core input callback. BSV support is compile-time gated; the local executable's feature and compatibility are unknown until execution. [CITED: RetroArch v1.22.2 `retroarch.c`, `input_driver.c`, `bsvmovie.c`](https://github.com/libretro/RetroArch/tree/v1.22.2) | **Use.** Extend the existing producer for both user ports and verify every actual sampled mask. |
| Existing stdin command pipe | Pinned RetroArch source has a `HAVE_STDIN_CMD` backend that consumes newline commands; the repo's isolated frontend config enables it and already allows `SAVE_STATE`, `LOAD_STATE`, `FRAMEADVANCE`, and other fixed commands. It controls frontend actions, not arbitrary frame-indexed RetroPad states. [CITED: RetroArch v1.22.2 `command.c`](https://github.com/libretro/RetroArch/blob/v1.22.2/command.c) | **Use** for state save/load and bounded frame control; extend the explicit command allowlist only for `HALT_REPLAY` and `PLAY_REPLAY_SLOT` lifecycle operations. |
| Network Control Interface (NCI) | Official docs describe UDP commands for frontend hotkeys/state/replay actions. Its state/button commands map named hotkeys; the inference is that this documented command surface does not express a frame-indexed two-port game-input schedule. It also adds a network listener/configuration. [CITED: [NCI docs](https://docs.libretro.com/development/retroarch/network-control-interface/)] | Do not enable it; stdin already provides the narrower process-local channel. |
| Remote RetroPad core | Official docs describe controlling another RetroArch instance over a network; it requires networking and a second instance and is not a deterministic frame schedule by itself. [CITED: [Remote RetroPad](https://docs.libretro.com/library/remote_retropad/)] | Do not add this second frontend or network path. |

### Local compatibility and foreground gate

This is **source-supported but not yet locally proven**. No RetroArch process, content, BIOS, private media, test, or preflight was run in this research. The BSV player and stdin command handlers are conditional on build features, so upstream tag `v1.22.2` does not prove that the installed pinned binary accepts the generated file or replay-slot command. [CITED: RetroArch v1.22.2 `retroarch.c`, `command.c`, `input/input_driver.c`, and `input/bsv/bsvmovie.c`](https://github.com/libretro/RetroArch/tree/v1.22.2)

The current full LB2 route still makes keyboard preflight and foreground activation mandatory: `smoke.preflight_keyboard_posting()` / `smoke.focus_owned_frontend(process)` are called before route actions; its active-scene replay branch also enters `HeldMVSKeys` and focuses the frontend. The source comment says, `A background RetroArch process can emit one video callback, then stop advancing before the game reaches readiness.` [VERIFIED: `tools/mvs/qualify_local_lb2.py:5940-5946,6048-6054`; `tests/libretro/retroarch_smoke.py:6245-6250`]

Therefore the revised 09-05 must first prove, on the exact pinned binary/core/content route and without changing Accessibility permissions or forcing foreground focus, that BSV reaches all expected core input samples and that process-local frame control advances real video/audio/guest callbacks. If no-focus progression stalls even though the input file is accepted, preserve that failure and request one bounded manual window-activation action only after recording the exact failure and confirming that no process-local frame-control path preserves the claim. A manual keyboard-input fallback is not currently established or authorized by this research.

**What remains execution-gated:** exact local `HAVE_BSV_MOVIE`/`HAVE_STDIN_CMD` support; startup replay alignment on the pinned macOS binary; two-port key semantics through Glueyneo's actual callback; replay-slot command behavior after fresh-process state load; foreground-free callback progression; and all existing actual route, action/omission audio, state-file, independent-witness, guest/video/audio/time, and both SRAM-policy evidence.

## Code Examples

Verified existing patterns only; implementation should add an explicit profile branch without changing MSX definitions:

```c
if ((!is_v3 && version != GN_MVS_MANIFEST_VERSION &&
     version != GN_MVS_MANIFEST_VERSION_LEGACY) ||
    profile != GN_MVS_PROFILE_MSX) {
    return GN_STATUS_UNSUPPORTED_PROFILE;
}
```

Source: [`src/instance.c:2781-2785`](src/instance.c). The current host importer returns a GNMV v3 bundle with `GN_MVS_PROFILE_MSX`, and the frontend checks that profile before admission. [VERIFIED: `src/host/mvs_archive.c:922-955`] [VERIFIED: `src/libretro/libretro_core.c:912-929`] LB2 should add a separate profile identity and explicit manifest contract; do not substitute new values into the MSX branch.

The status in that branch is an existing public enum value; source declaration quote: `GN_STATUS_INVALID_MEDIA, GN_STATUS_UNSUPPORTED_PROFILE, GN_STATUS_OUT_OF_MEMORY`. [VERIFIED: `include/glueyneo/glueyneo.h:202-209`]

Candidate replacement already commits only after candidate construction and identity calculation: source order is `gn_mvs_media_identity(candidate, candidate->mvs_media_identity);`, `candidate->mvs_media_identity_valid = 1u;`, `*out_candidate = candidate;`, followed by `instance->image = candidate;` and `gn_free_image(previous);`. [VERIFIED: `src/instance.c:2940-2956`] Preserve that candidate/commit ordering for LB2 media and state.

## State of the Art

| Existing approach | Phase 09 direction | Why |
|---|---|---|
| Single MSX-specific selected archive manifest, 13 source identities and 8-role output | Add explicit target LB2 identity/role transforms and finite ambiguity resolution | LOAD-02 requires selected LB2 plus verified renames and unambiguous merged archives. |
| MSX hard-coded 64 MiB max media and 10 MiB sample map | Keep MSX limits/identity unchanged; define checked LB2 profile extents including 70 MiB normalized role total and 16 MiB sample bank | Prevent profile assumptions from crossing old compatibility contracts. |
| Special MSLUGX protection decode reached for every native MVS read in its address window | Scope any special handler by profile after comparing pinned LB2 registration/maps | Pinned MAME sets LB2 on standard base configuration, not MSLUGX configuration. |
| Existing state header distinguishes MSX/config/media | Preserve old accepted bytes and extend identity for LB2 without merging state/replay/save/ABI identities | STATE-05 requires cross-game rejection and no mutation while old routes survive. |
| Keyboard posting and native-only replay as input proof | RetroArch BSV replay observed at the core input callback | The actual frontend must receive the controls; a core-only replay cannot establish that. The generated BSV feature remains local-binary gated. |

These are source-contract comparisons, not claims that LB2 support has already been implemented. The missing LB2 profile and actual RetroArch evidence remain phase work.

## Project Constraints (from AGENTS.md)

- Keep core/runtime dependencies in C by default, use the existing narrow YMFM exception, and do not add dependencies for this profile without evidence that existing code cannot express it. [VERIFIED: `AGENTS.md`, Engineering]
- Keep native core independent of filesystem, frontend, graphics/audio devices, network, secrets and wall clock; use opaque per-instance ownership, checked buffers/errors and deterministic guest time. [VERIFIED: `AGENTS.md`, Engineering]
- Audit reused CPU/audio state for mutable globals and callback/init races; a context API alone does not prove instance isolation. [VERIFIED: `AGENTS.md`, Engineering]
- Preserve hardware slowdown and distinct guest/host pacing. Keep durable save, emulator state, replay and public ABI identities separate. Verify actual state continuation and instance isolation before claiming them. [VERIFIED: `AGENTS.md`, Engineering]
- Keep private/commercial ROM, BIOS, saves, captures and private test outputs outside Git and public CI. A hash is byte identity, not redistribution permission. [VERIFIED: `AGENTS.md`, Public repository hygiene]
- Research uses primary sources with exact revision, supported claim, uncertainty and oracle ancestry; reference-emulator output is not hardware truth. [VERIFIED: `AGENTS.md`, Evidence and documentation]
- Pair each behavior change with automated evidence and documentation; preserve failed outcomes, avoid altering goldens or weakening acceptance to get a green result, and keep test cost proportional to fault value. [VERIFIED: `AGENTS.md`, Evidence and documentation]
- Prefer concrete modules, explicit byte order and checked resource limits; preserve imported notices and document ownership/update plans. Do not add speculative optimization or a dependency without measured/evidenced need. [VERIFIED: `AGENTS.md`, Engineering; Public repository hygiene]
- Keep unsupported/skipped/unknown outcomes explicit; bind any release/performance claim to exact code, dependencies, configuration and inputs. [VERIFIED: `AGENTS.md`, Evidence and documentation]
- For automated frontend qualification, prefer deterministic simulated input and process-local commands when they preserve the claim; use OS Accessibility and foreground input only when no equivalent path is established. [VERIFIED: `AGENTS.md`, Engineering]
- Keep external research repositories read-only; preserve the existing narrow profile compatibility boundary rather than broad platform claims. [VERIFIED: `AGENTS.md`, Public repository hygiene; Glueyneo working rules]
- For this phase, Phase 08's deferred owner stop remains binding. Do not treat its receipts as this phase's acceptance or launch its campaign; actual RetroArch proof belongs in the phase's authorized implementation step. [VERIFIED: Phase 09 `09-CONTEXT.md` and Phase 08 `08-06-SUMMARY.md`]

## Sources

### Primary emulator source (pinned revisions)

- [MAME `neogeo.cpp`, revision `31e52312c59e4d60d70235118bcbccd220f5232e`](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp) — LB2 later-revision ROM manifest, board registration, bank select, interrupt schedule and protection installation.
- [MAME `neogeo.h`, same revision](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.h) — clock constants.
- [MAME `ymopn.cpp`, same revision](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/devices/sound/ymopn.cpp) — YM2610 sample-address mapping.
- [FBNeo `d_neogeo.cpp`, revision `14b0051398ff173f73ba0dba304c55db68f17582`](https://github.com/finalburnneo/FBNeo/blob/14b0051398ff173f73ba0dba304c55db68f17582/src/burn/drv/neogeo/d_neogeo.cpp) — independent pinned member names, sizes, checksums and load arrangement.
- [OWASP ASVS 5.0.0](https://asvs.owasp.org/) — security category names relevant to archive/media/state boundaries.

### In-repository source of truth

- `include/glueyneo/glueyneo.h`: public MSX profile, current sizes/limits and role/layout enum.
- `src/host/mvs_archive.c`, `docs/mvs-media.md`: importer identities, parser caps, memory ownership and format.
- `src/instance.c`, `src/mvs/mvs_bus.c`: candidate validation/commit, bus and sound seams, state/profile identity.
- `src/libretro/libretro_core.c`, `docs/audio-contract.md`, `docs/frontend-continuation.md`, `docs/native-state.md`: frontend, callback PCM, state and SRAM policy.
- Phase 09 `09-CONTEXT.md`; Phase 08 `08-CONTEXT.md`, `08-06-SUMMARY.md`; preparation decision and scope records listed in phase context. These provide project decisions/status, not emulator/hardware evidence.

### RetroArch frontend input and command sources

- [RetroArch v1.22.2 `retroarch.c`](https://github.com/libretro/RetroArch/blob/v1.22.2/retroarch.c) — command-line replay startup option; compile-time BSV feature boundary.
- [RetroArch v1.22.2 `input_driver.c`](https://github.com/libretro/RetroArch/blob/v1.22.2/input/input_driver.c) and [`input/bsv/bsvmovie.c`](https://github.com/libretro/RetroArch/blob/v1.22.2/input/bsv/bsvmovie.c) — replayed controller reads and BSV frame/input decoding.
- [RetroArch v1.22.2 `command.c`](https://github.com/libretro/RetroArch/blob/v1.22.2/command.c) — `HAVE_STDIN_CMD` input command backend and command parsing; the compile guard means source availability is not proof of local binary support.
- [RetroArch v1.22.2 `task_save.c`](https://github.com/libretro/RetroArch/blob/v1.22.2/tasks/task_save.c) — frontend replay metadata capture/restore and replay-cancellation behavior when a state lacks replay metadata.
- [RetroArch Network Control Interface](https://docs.libretro.com/development/retroarch/network-control-interface/) — official command inventory and UDP startup/configuration requirements; commands are frontend actions rather than frame-indexed controller values.
- [Remote RetroPad](https://docs.libretro.com/library/remote_retropad/) — official second-instance/network control design; considered and not recommended for this route.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — based on current repository files and pinned dependency metadata.
- Media manifest/layout: MEDIUM — cross-checked pinned MAME and FBNeo source; does not establish private-media identity or rights.
- Architecture and importer seams: HIGH — directly inspected current implementation and contracts.
- Simulated frontend input path: MEDIUM — pinned upstream BSV and command sources plus the existing in-repo producer support the design; the installed binary, full two-port route and foreground-free progression have not been executed.
- Game-specific route effects, audio thresholds and actual continuation: LOW — no media/process/runtime was inspected or launched; the pair/action/ceiling targets are fixed planning choices whose reachability and effects remain assumptions.
- Board behavior: MEDIUM — pinned MAME/FBNeo reference behavior; no original-silicon claim.

**Research date:** 2026-11-08
**Valid until:** 2026-12-01 for codebase contracts; re-check pinned external manifests if source revisions change.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|---|---|---|
| A1 | The fixed planning target P1 Kaede vs. P2 Moriya is a reachable stable match; selector mechanics remain unverified. | Bounded gameplay route | Preserve any reachability failure and halt for a decision checkpoint before changing the selected pair. |
| A2 | The fixed planning ceiling of 3,600 guest frames is enough to reach the first match. | Bounded gameplay route | A timeout remains failure/blocked evidence; halt for a decision checkpoint before changing the ceiling. |
| A3 | A 134 MiB expanded selected-mode archive limit can classify known merged MSX+LB2 members within parser-owned memory bounds. | Resource bounds | Parser may need a different finite limit or streamed candidate strategy. |
| A4 | The normalized LB2 payload will use current GNMV framing plus enough new profile/role IDs without a public ABI break. | Summary / identity | If current framing cannot express profile identity safely, planning must resolve format/version compatibility. |
| A5 | Existing YMFM can represent the LB2 YM2610 address regions by profile-specific callback extents alone. | Sound path | Additional board wiring or chip configuration may be required. |
| A6 | Callback PCM metrics can distinguish action-correlated sound in the selected short window. | Audio oracle | The action may be silent/inaudible in PCM at the chosen window; use a new bounded window, not a physical-audibility claim. |
| A7 | A fixed 120-guest-frame music interval and 30-frame action interval with nonzero callback samples and matched bytewise PCM comparison are sufficient bounded audio thresholds. | Bounded audio oracle | The selected game may need different windows; keep thresholds tied to guest frames and adjust only with authorized evidence. |
| A8 | The fixed active-match sequence RIGHT 8 / neutral 1 / A 1 / neutral 30 guest frames produces visible P1 movement/attack and release. | Bounded gameplay route | Effects remain unknown; preserve any failure and halt for a decision checkpoint before changing the selected schedule. |
| A9 | The exact pinned macOS RetroArch executable includes the BSV and stdin command features and can advance actual core callbacks without forcing foreground focus. | D9-07 input route | A missing feature, bad replay alignment, or no-focus stall keeps the route blocked/unknown; preserve the result and request only the bounded manual action justified by that exact failure. |

## Research Resolution and Execution-Gated Evidence

These six profile/workstream dispositions and the added D9-07 input decision are assigned; no planning decision is left unowned. Empirical unknowns remain explicit and no row claims implementation, supplied-media, gameplay, audio or hardware success.

| Topic | Planning disposition | Exact plan/task owner | Evidence required during authorized execution | Still unknown |
|---|---|---|---|---|
| Supplied-member mapping | Use the pinned MAME/FBNeo later-revision lastbld2 manifest, exact lengths/digests/transforms and shared board roles as the expected map. Keep private bytes/rights outside Git and public CI. | 09-01-01 (private admission); 09-01-02 (layout/alias controls) | Local member identity/transform validation and locally established authority to use the supplied inputs; synthetic normalization/ambiguity controls. | Supplied bytes, mapping match, provenance and rights have not been inspected or established. |
| Route target and mechanics | Per D9-01 select P1 Kaede vs. P2 Moriya now; active-match RIGHT 8 / neutral 1 / A 1 / neutral 30 guest frames, 3,600-guest-frame ceiling. Use the game's ordinary stage/default and record the actual stage privately. First authorized route records title/start/selector mechanics for this fixed target. Halt for a decision checkpoint before changing pair, schedule or ceiling if evidence fails. | 09-01-01 | Ordered real title/selection/active-match predicates, exact selector input/frame receipt, visible movement/attack/release and bounded exit. | Reachability, selector mechanics and video/action/audio effects remain unverified; no stage coverage. |
| Resource/work limits | Choose finite targets of 134 MiB expanded selected-mode input and 1,920 candidate comparisons while retaining existing raw/member/entry and MSX caps. The 206 MiB parser and 204 MiB native replacement byte-buffer subtotals are arithmetic estimates, not RSS or platform qualification. | 09-01-02 (bounds/allocation); 09-01-01 (native role admission) | Inclusive boundary and failure-injection tests, owned-allocation instrumentation and scratch/output/old+candidate coexistence accounting including machine/audio/state overhead. | Successful layout admission, actual peak allocation/RSS and platform practicality remain unmeasured. |
| Protection/banking | Use the standard LB2 profile/bank assumptions from pinned reference metadata, bank-zero invalid-page fallback and MSX-only protection dispatch. | 09-01-01 | Generated bank/protection edge assertions plus bounded actual guest traces and focused regressions for reached faults. | Original-hardware correctness and actual supplied-game behavior remain unverified; metadata is a reference-emulator oracle. |
| PCM thresholds | Choose A7's candidate acceptance thresholds: 120 active-match music frames, a nonzero callback sample in each 30-frame block, and a 30-frame post-action window with identical-prefix and differing action/control PCM. Calibrate/freeze before acceptance using matched action-omission evidence; preserve failures. | 09-01-03 | Exact guest-frame/sample/encoding/count identities, nonzero/peak/RMS metrics, matched-prefix and omitted-action raw callback PCM comparisons. | Stability/sufficiency for this content remain unverified; callback evidence cannot establish physical audibility. |
| Older MSX snapshots | Preserve prior accepted MSX identity/codec meanings and future continuation using byte-preserved parent-revision state or an independently pinned canonical old-writer fixture. | 09-02-02 | Provenance-bound generated old-writer bytes restored by the new reader, expected future guest/video/PCM/time and atomic cross-profile rejection. | Compatibility of the changed implementation remains unproved until those regressions run. |
| D9-07 frontend input | Use input-only RetroArch BSV replay for the actual route, extend the producer to P1/P2 and compare each sampled callback; use the existing stdin pipe for state operations and a separate suffix replay after state load. | 09-05 input-path task, then route/audio and continuation/policy tasks | Exact pinned executable/core/content/BIOS/config identities; replay input samples match all requested frames; route predicates, callback video/PCM/time and independent witness pass; both SRAM policies remain separate; no keyboard preflight or forced focus in the successful path. | Local BSV/stdin feature support, launch offset, two-port callback mapping, replay-slot start after restore and no-focus progression have not been proven. |

## Planning Resolution

There is no unresolved planning choice for this research item. Plan 09-05 Task 01 owns a bounded check of whether the installed pinned RetroArch build accepts the generated BSV and process-local replay commands, delivers both ports' inputs, starts a suffix after fresh-process state load, and advances callbacks without forced foreground focus. It records exact build/command/config/core identity and every sampled mask before Tasks 02 and 03 can proceed.

**Local support remains unknown until Task 01 executes.** Upstream v1.22.2 source demonstrates only that the relevant BSV and stdin command paths exist behind build features; it does not establish this installation's features or behavior. A nonpass, missing evidence or progression stall remains a retained failure and stops subsequent route/state acceptance. Any bounded manual activation would require separate user approval after evidence shows it is necessary; no such action is authorized by this plan.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|---|---|---|---|---|
| CMake | build/test workflow | ✓ | 4.4.3 | None needed for current local profile; target platform support remains separately qualified. |
| Apple Clang | local native build | ✓ | 21.0.1 | Project-supported compiler matrix, not established by this probe. |
| Python 3 | host tooling and frontend observers | ✓ | 3.14.4 | None identified; project scripts must confirm actual version support affirmatively. |
| RetroArch executable | planned actual frontend proof | Unknown (not checked in this research) | — | No equivalent for the actual-RetroArch requirement. |
| Selected LB2 archive, BIOS and firmware | profile loading/gameplay | Unknown by design | — | Authorized private implementation setup must verify availability; no public fixture substitute establishes the commercial route. |
| Pinned MAME/FBNeo checkout | manifest/research comparison | Source files retrieved at pins | `31e52312c59e4d60d70235118bcbccd220f5232e`; `14b0051398ff173f73ba0dba304c55db68f17582` | Cited pinned source links in this report. |

No RetroArch executable or game was launched. Its path, version, conditional BSV/stdin feature support, correct core loading, content availability and route behavior were not checked in this research.

## Validation Architecture

`.planning/config.json` explicitly sets `"nyquist_validation": true`; the default build and test commands are exactly `"build_command": "cmake --preset owned-debug && cmake --build --preset owned-debug"` and `"test_command": "ctest --preset owned-debug"`. [VERIFIED: `.planning/config.json:workflow`] No tests/builds were run in this research-only pass.

### Test Framework

| Property | Value |
|---|---|
| Framework | CTest wrapping existing Unity C tests and Python observers |
| Config file | `CMakeLists.txt` and `CMakePresets.json` |
| Quick run command | `ctest --preset owned-debug -R 'mvs_(media_contract|import_contract|import_mutation|board_cartridge|board_sound)|libretro_mvs_state_(contract|rejection)|libretro_mvs_retention|libretro_frontend_observer|sdk_state_(identity|process)'` |
| Full suite command | `ctest --preset owned-debug` |

The filtered command is a planning candidate assembled from current CMake test registration, not measured as under 30 seconds; current importer/observer contracts may exceed a quick-task budget. Do not split/disable existing controls merely to make a command faster.

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|---|---|---|---|---|
| LOAD-02 | selected members, renamed-member identity, merged archive unique complete target, ambiguity rejection, finite expansion/candidate limits, old formats unchanged | native/importer unit + mutation | `ctest --preset owned-debug -R 'mvs_(media_contract|import_contract|import_mutation)'` | Existing tests exist; add LB2-specific fixtures/tests without real commercial bytes. |
| PLAY-02 | first-match bounded route with coherent video, P1 move/action, music plus action callback PCM and matched control; confirm both ports' scheduled game controls in actual RetroArch input callbacks | synthetic native tests + actual RetroArch integration | `ctest --preset owned-debug -R 'mvs_(boot_checkpoint|callback_contract|board_video|board_sound)|qualification_frontend_smoke'`, followed by the authorized actual RetroArch route | Encoder tests exist for the current P1-only BSV helper; extend for P1/P2 and prove the exact pinned frontend path in the authorized phase. |
| FRONT-04 | fresh-process state restore, suffix continuity across guest/video/audio/time and two SRAM policies | native process tests + actual RetroArch frontend | `ctest --preset owned-debug -R 'libretro_mvs_state_(contract|rejection)|libretro_mvs_retention|sdk_state_(continuation|process)'` | Existing tests exist for MSX; LB2 coverage and actual frontend route are new. |
| STATE-05 | media/profile/config identity separation, cross-profile restore reject without mutation, prior profile/save/snapshot contracts retained | unit/negative regression | `ctest --preset owned-debug -R 'mvs_media_contract|libretro_mvs_state_rejection|libretro_mvs_retention|sdk_state_identity|sdk_state_hostile'` | Existing coverage exists; LB2 identity and atomic rejection are new. |

### Wave 0 Gaps

- [ ] LB2-safe generated normalized media fixtures and profile validation/identity regressions.
- [ ] Importer fixture matrix for verified renames, unambiguous merged archives, conflicting role candidates, competing complete images, expansion/candidate boundaries and allocation failures.
- [ ] Native trace coverage for bank edge/fallback, profile-gated MSLUGX handler, YM2610 16 MiB sample bounds, and deterministic active-match checkpoints.
- [ ] New private-media-excluding actual RetroArch receipt schema for route and fresh-process state comparisons; receipts must redact/private-path-check and stay out of Git/public CI when they contain private-derived data.
- [ ] Extend input-only BSV generation from port 0 to both RetroPad ports, cover coin 2/P2 selection in generated controls, and verify actual callback masks.
- [ ] Add a separate BSV suffix start after fresh-process state load, with actual process-local replay command acknowledgements and the same continuation output witness.
- [ ] Prove actual RetroArch video/audio/guest callback progression without keyboard-event preflight or foreground activation before making no-Accessibility/no-focus the accepted routine route. Never infer this from the BSV codec unit tests.
- [ ] Existing MSX/GNFX/GNMV and accepted state/save compatibility regressions remain required; do not rewrite their golden identities as part of LB2 admission.

## Security Domain

`.planning/config.json` explicitly sets `"security_enforcement": true`, `"security_asvs_level": 1`. [VERIFIED: `.planning/config.json:workflow`] ASVS 5.0.0 categories were reorganized, so use the current standard rather than old V2–V6 numbering. [CITED: [OWASP ASVS 5.0.0](https://asvs.owasp.org/)]

| ASVS 5.0 category | Applies | Standard control |
|---|---|---|
| V1 Encoding and Sanitization | Limited | Treat ZIP names/metadata and frontend receipt strings as untrusted; normalize safely. |
| V2 Validation and Business Logic | Yes | Validate bounded lengths, role identities, uniqueness, profile/config compatibility and no-mutation rejection. |
| V5 File Handling | Yes | Check ZIP central/local metadata, compression/expanded sizes, path/name encodings, count and arithmetic; do not extract paths to filesystem. |
| V6 Authentication | No | No user authentication surface in this offline core phase. |
| V7 Session Management | No | No server session surface. |
| V8 Authorization | No | No authorization surface. |
| V11 Cryptography | Limited | Reuse existing identity hashes as identity checks only; checksum/hash identity is not proof of media legality or trust. No new protocol/secret handling. |
| V16 Security Logging and Error Handling | Yes | Stable non-sensitive rejection categories; do not expose private absolute paths, ROM bytes, BIOS or captured PCM in public diagnostics. |

### Known threat patterns

| Pattern | STRIDE | Standard mitigation |
|---|---|---|
| ZIP bombs, integer overflow, local/central header disagreement | Denial of service / Tampering | Existing checked finite archive and expanded/member limits; enforce total and per-role limits before allocation/copy. |
| Conflicting candidates or duplicate role aliases | Tampering | Candidate identity set must resolve to exactly one complete normalized target; reject ambiguity atomically. |
| Malformed or cross-profile state | Tampering / Elevation of privilege | Validate exact profile/config/media and section bounds before mutation; preserve live-state digest on rejection. |
| Private ROM/BIOS or derived observer artifact in logs/CI | Information disclosure | Keep private assets and derived captures outside Git/public CI; redact paths and avoid dumping bytes/environment. |

### Pattern 3: Board map and protection are profile-specific

MAME's LB2 registration uses `neobase` and `empty_init`; the `MSLUGX` protection handler is installed only in the MSLUGX special configuration. MAME's standard bank-select writes at `$2ffff0-$2fffff` select the low-three-bit bank; a bank maps a 1 MiB page beginning at `(bank + 1) * 1 MiB`, with an invalid page falling back to bank zero. [CITED: MAME `neogeo.cpp` standard bank write](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L1141-L1160) [CITED: MAME fixed/banked and MSLUGX install paths](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L1392-L1448) [CITED: MAME LB2 game registration](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L12015)

The current implementation decodes the MSLUGX address range unconditionally whenever an MVS instance reads it. Exact in-repo code: `return address >= UINT32_C(0x2fffe0) && address <= UINT32_C(0x2fffef);`; and in `gn_read16`: `if (gn_mvs_mslugx_protection_decode(address)) {`. [VERIFIED: `src/instance.c:1090-1093,1160-1168`] This is an explicit profile seam: qualify whether LB2 code touches this window and gate the special handler by board/profile, so LB2 gets standard cartridge/I/O behavior rather than inheriting an unrelated game's protection model. MAME is the pinned behavioral comparison source, not silicon truth.

Current project bus windows are P1 and P2/bank windows with work/save RAM and BIOS overlays. Exact source constants are `#define GN_MVS_P2_WINDOW_START UINT32_C(0x200000)`, `#define GN_MVS_P2_WINDOW_END UINT32_C(0x2fffff)`, and `#define GN_MVS_PROGRAM_BANK_BYTES UINT64_C(0x100000)`. [VERIFIED: `src/mvs/mvs_bus.c:138-145`] Existing bank selection masks to 3 bits and falls back when the selected base exceeds the loaded program. [VERIFIED: `src/instance.c:1403-1425`] A 5 MiB P image has the fixed first 1 MiB plus four complete 1 MiB bank pages; banks beyond those pages should use the documented bank-zero fallback. The exact LB2 access path remains unverified.

### Pattern 4: Preserve deterministic clock and make unsupported peripherals visible

MAME documents a 24 MHz Neo Geo main master clock, 12 MHz 68000, 4 MHz audio CPU, 8 MHz YM2610 and 6 MHz pixel clock; its driver also models VBlank/raster interrupt timers and acknowledgements. [CITED: MAME `neogeo.h` clock definitions](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.h#L32-L40) [CITED: MAME interrupt scheduling](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L750-L875) These are reference-emulator model values, not evidence of original board timing. The core keeps guest cycles distinct from host pacing; maintain fixed frame/cycle stepping and per-instance interrupt state. The existing media note says display-position interrupt emulation is not implemented. [VERIFIED: `docs/mvs-media.md:626`]

The native timing constants are local source definitions; quote for planning: `#define GN_MVS_LINE_CYCLES UINT64_C(768)`, `#define GN_MVS_FRAME_LINES UINT64_C(264)`, `#define GN_MVS_FRAME_CYCLES (GN_MVS_LINE_CYCLES * GN_MVS_FRAME_LINES)`. [VERIFIED: `src/instance.c:29-37`] Their comments describe MAME-differential evidence; review the oracle ancestry before using them as LB2 acceptance thresholds. Avoid importing MAME wall-clock scheduling or framebuffer pacing into the native core.

### Pattern 5: Observe the existing YM2610 path at the frontend boundary

MAME's YM2610 setup maps the sample/ADPCM-A region and maps the ADPCM-B address space to A when B is absent; the LB2 MAME region includes V1-V4 as ADPCM-A data. [CITED: MAME YMOPN memory mapping](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/devices/sound/ymopn.cpp#L180-L215) Native sound currently creates YM callbacks with both A and B extents hard-coded to the MSX `GN_MVS_SAMPLES_BYTES` value. Exact existing tuple: `(uint32_t)GN_MVS_SAMPLES_BYTES, (uint32_t)GN_MVS_SAMPLES_BYTES, 0u`. [VERIFIED: `src/mvs/mvs_bus.c:589-605`] LB2 needs a profile-specific sample extent (16 MiB per manifest), and callback address-range checks must use the owned sample role size, not a widened unchecked pointer range.

The existing audio contract states: “The native MVS API returns caller-owned signed 16-bit interleaved stereo PCM at 48 kHz.” Callback delivery proves generated/submitted PCM only; it does not prove output-device playback. [VERIFIED: `docs/audio-contract.md:3-9,69-101`] The smoke harness likewise states that RetroArch forwards raw recorder input before mute, resampler, DSP, and device output. [VERIFIED: `tests/libretro/retroarch_smoke.py:2634-2639`]

**Bounded audio oracle:** In the actual authorized RetroArch run, record one deterministic in-match route with a fixed action and a matched route without that action, each with input release and identical configuration. Require sustained callback PCM during the in-match music interval plus an action-window PCM change above a preregistered floor compared with the matched control; bind sample count, nonzero-frame share, peak/RMS and route/frame ranges to exact core/frontend/config/content identities. Keep the window short and cap the route. Thresholds should be calibrated with the accepted profile's callback path during implementation; no guessed numeric threshold is verified here. This separates action-correlated PCM from an evolving music bed but does not prove physical audibility, correct timbre, all effects or sample-bank completeness.

Candidate measurable audio thresholds `[ASSUMED]`: record 120 guest frames from the active-match checkpoint as the music window and require callback PCM with at least one nonzero sample in each consecutive 30-frame block. Capture the 30 frames after P1 A input and compare with the same checkpoint/prefix and neutral suffix but A omitted; require a nonzero sample in both action/control windows, an identical-prefix PCM digest, and different action/control window digests. Bind frame ranges, sample counts and hashes to local qualification evidence, keeping private-derived PCM outside Git/public CI. Change these candidate window lengths only if authorized evidence shows they cannot represent sustained in-match music or the P1 action; this observes callback output, not physical playback.

### Pattern 6: State compatibility is continuation, not save-game durability

Current media identity hashes profile/config plus present roles and bytes. Exact code values include `gn_sha256_u32(&sha, GN_MVS_PROFILE_MSX);` and `gn_sha256_u32(&sha, UINT32_C(2)); /* MVS native-state configuration v1. */`; its identity domain is `static const uint8_t domain[] = "Glueyneo MVS native state media v1";`. The header definitions are `#define GN_STATE_FORMAT_V1_ID UINT32_C(1)` and `#define GN_STATE_REPLAY_V1_ID UINT32_C(1)`; native MVS configuration/section definitions are `#define GN_STATE_MVS_CONFIGURATION_V1 UINT32_C(2)` and `#define GN_STATE_MVS_SECTION_COUNT UINT32_C(5)`. [VERIFIED: `src/instance.c:1907-1930,3002-3005,3850-3858`] [VERIFIED: `include/glueyneo/glueyneo.h:63-64`] Retain old MSX values and accepted snapshots; introduce LB2 identity/config distinctly without reinterpreting old profile bytes. Add compatibility rejection before any live-state mutation and exercise the candidate state on a separate instance or decoded candidate.

Libretro serialization is a fixed-capacity state capture/restore wrapper; it requires exact state size on restore. [VERIFIED: `src/libretro/libretro_core.c:1451-1477`] Existing frontend continuation documentation distinguishes the emulator snapshot from durable SRAM and documents two SRAM restore policies: historical snapshot SRAM versus preserving current SRAM; it also sets periodic autosave interval to zero during state operations. [VERIFIED: `docs/frontend-continuation.md:35-43,90-123`] Do not conflate state continuation with the game's own save data or crash durability.

**Witness structure:** At a completed frame boundary after neutral input, capture one state. Independently run the same pinned core/content/firmware/config from reset through the same prefix, save its continuation point as witness, then in a new process restore the captured state and replay the fixed suffix. Compare checkpoint guest state/guest cycles, rendered frame hashes, callback PCM windows, and emulated time against the independent witness. Exercise wrong-game/config restore rejection separately and verify the existing live machine digest/frame/time/save state did not change. Repeat state tests for both documented SRAM policy outcomes with autosave disabled. The exact implementation must avoid using a post-restore mutable state as its own oracle.

## Recommended Bounded Gameplay Route

Fixed planned P1 active-match schedule per D9-01: hold `GN_MVS_INPUT_P1_RIGHT` for 8 guest frames, neutral for 1, press `GN_MVS_INPUT_P1_A` for 1, then neutral for 30. The controls/durations are selected now; their visible movement/attack/release effects remain execution-gated assumptions A1/A8. Bind these exact steps into the route identity. The public input definitions are quoted below.

The route must prove only the required first match and controlled P1 exchange. The selected planning target is **Kaede (P1) vs. Moriya (P2/CPU opponent)**. Use the game's ordinary stage/default and bind what actually occurs in the private receipt; stage selection/coverage is not required. No commercial payload was examined and neither pinned manifest nor emulator metadata proves reachability. During authorized execution record the title/start and selector mechanics, coordinates/confirmation and exact guest-frame inputs from the first authorized route for this already fixed pair; bind them into the route specification. If the selected pair or fixed active-match schedule is not reachable/effective within the fixed ceiling, preserve that failure and halt for a reversible-route decision checkpoint before changing the target.

The public P1 input definitions currently quote as `#define GN_MVS_INPUT_P1_RIGHT UINT32_C(0x00000020)` and `#define GN_MVS_INPUT_P1_A UINT32_C(0x00000040)`; title/credit/start definitions are `#define GN_MVS_INPUT_COIN1 UINT32_C(0x00000001)` and `#define GN_MVS_INPUT_P1_START UINT32_C(0x00000002)`. [VERIFIED: `include/glueyneo/glueyneo.h:31-45`] Use steps keyed by guest frame/cycle, not host sleeps: record credit/start and selector mechanics leading to Kaede versus Moriya; wait for the first active round; release all inputs; execute exactly RIGHT 8 / neutral 1 / A 1 / neutral 30 guest frames and stop after the controlled exchange. Selector mechanics and input-to-action mapping remain empirically unknown. The 3,600-guest-frame ceiling is a fixed planning target, not a verified time-to-match. Store ordered title/selection/match checkpoints with stable video/frame predicates plus input observation. A timeout is failure/blocked evidence; halt for a decision checkpoint before changing pair, active-match schedule or ceiling.

Keep music-plus-action recording on the same bounded active-match segment and run a matched action-free segment from the same deterministic checkpoint. Compare raw callback PCM at identical guest-time windows; report exact sample count and PCM statistics/identity without claiming physical playback. A7's 120 music frames / 30-frame blocks / 30-frame action window are chosen candidate acceptance thresholds now; task 09-01-03 calibrates and freezes them with matched action-omission evidence before acceptance. They are not measured or verified results.

The selected pair, complete RIGHT 8 / neutral 1 / A 1 / neutral 30 active-match schedule and 3,600-guest-frame ceiling are decided in planning. Only their empirical reachability/effects and recorded title/start/selector mechanics await authorized execution.

## Recommended State Continuation Slice

Split evidence into small tasks: (1) native profile/media identity and incompatible-restore no-mutation test; (2) deterministic capture/restore across two instances/processes with guest-state and video/audio/time witness; (3) actual RetroArch serialization at the designated active-match boundary, frontend restart/restore, fixed suffix and raw callback observer; (4) separate SRAM-policy checks with periodic autosave disabled. Keep actual frontend evidence at the phase's implementation frontier; discussion and this research supply no runtime proof.

The independent witness should be generated from a fresh process that executes the same fixed prefix without restoring the captured state. The restore process should load identical pinned core, exact firmware/content, config and content identity, then restore through RetroArch and execute a predetermined neutral/input suffix. Compare subsequent guest state, frame sequence/hash, callback PCM window, and deterministic guest time. Include both accepted continuation policy outcomes: restore historical SRAM and preserve current SRAM. For incompatible game/config restore, confirm rejection leaves live guest state, rendered output, emitted audio progression, emulated time and SRAM unchanged. Disable periodic autosave around capture/restore and never share a mutable in-process image as both expected and actual output.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---|---|---|---|
| ZIP compression, length handling | a new decompressor or archive framework | bounded existing host parser + vendored zlib | The current parser owns checked expansion/candidate lifetime; retain finite limits and current error vocabulary. |
| YM2610 behavior | another audio chip or ad-hoc PCM synthesizer | existing pinned YMFM path | Full chip timers/registers/ADPCM are complex and existing code owns callbacks/state. |
| Public identity compatibility | reinterpret MSX state or rename its ABI/state IDs | explicit profile/config/media domains in the existing state identity scheme | Durable save, state, replay and ABI are distinct compatibility surfaces. |
| Physical-audio claims | infer speaker audibility from a callback file | existing raw callback observer and matched deterministic route | The callback precedes device processing and physical playback. |
| “Working game” from metadata | declare success from ROM names/CRC/source emulator | actual bounded RetroArch route plus independent state witness | Reference manifests establish layout; behavior still needs runtime evidence. |
| Frontend game-input routing | use CoreGraphics key posting or native-only replay as the acceptance input path | actual RetroArch BSV replay plus exact sampled-input callback checks | This drives and observes the pinned frontend's own input route; add only the missing second-port encoding. |

**Key insight:** The most failure-prone work is the profile contract crossing archive, native memory, board/protection, audio extents, frontend and state identity. Preserve those boundaries and avoid a generalized catalogue or frontend abstraction for one explicitly selected game.

## Common Pitfalls

### Pitfall 1: Treating reference metadata as supplied-media or hardware proof
**What goes wrong:** An archive is admitted or behavior claimed solely because its basename or source manifest looks right. **Why:** MAME/FBNeo manifests are emulator catalog metadata. **How to avoid:** Normalize members by exact pinned identity; implementation validates user's private media only within the authorized step and records a private/off-repo result. Compare behavior against pinned MAME/FBNeo while labeling that comparison. **Warning sign:** Acceptance text says “hardware verified” or trusts ZIP order/name.

### Pitfall 2: Letting the MSX template leak into LB2 extents or protection
**What goes wrong:** Fixed 10 MiB sample size, 64 MiB media ceiling, eight-region MSX header, or unconditional MSLUGX protection is reused. **Why:** Current profile/manifest/audio callbacks are MSX-shaped. **How to avoid:** Explicit profile, role sizes and sample-window bounds, profile-gated special protection, separate old format/identity acceptance. **Warning sign:** Large roles are truncated/rejected or LB2 ROM reads enter the MSLUGX challenge handler.

### Pitfall 3: Greedy archive matching or overbroad candidate search
**What goes wrong:** ZIP order/basename wins, conflicting roles overwrite each other, or candidate enumeration grows without a finite budget. **Why:** Current importer has 13 source identity slots and fixed 8-role output, not LB2's 14 game members plus alternate/merged candidates. **How to avoid:** Count distinct pinned identities; require one complete image; explicitly bound entries/candidates, arithmetic, compressed input, member size, combined expansion, normalized output and simultaneously live buffers. **Warning sign:** one ambiguous merge is accepted or allocations scale without a checked cap.

### Pitfall 4: Confusing progress with a successful state restore
**What goes wrong:** A state parses or save RAM survives but the live game diverges after a fresh process. **Why:** Guest/video/audio/time continuity and SRAM policy are separate. **How to avoid:** Captured-state restore versus independent reset-prefix witness; compare suffix and outputs after restore; test both SRAM modes with autosave disabled. **Warning sign:** state-size acceptance is treated as continuation proof.

### Pitfall 5: Making the route unbounded or semantically vague
**What goes wrong:** Progress means “ran for a while,” a fight may never start, or sound is only title music. **How to avoid:** Fixed action schedule, explicit title/selection/match checkpoints, hard frame/cycle cap, input release, active music interval, action/control PCM pair. **Warning sign:** route can complete via attract mode or no action-correlated audio is recorded.

### Pitfall 6: Treating BSV source support as local frontend proof or replay state as core state
**What goes wrong:** A build missing the conditional BSV feature is assumed to accept the generated replay, P2 selector controls are left neutral, or an input replay is assumed to survive a fresh-process state load. **Why:** The existing helper writes port 0 only; RetroArch's feature is build-gated, and its state loader can cancel a replay when the state has no replay block. **How to avoid:** Check each actual sampled port/button, stop the first replay at the neutral checkpoint, save/load the frontend state through the owned process stdin channel, then start a separate bounded suffix replay after load. Verify foreground-free callback progression on the exact installed build. **Warning signs:** replay launch silently does nothing, sampled masks diverge, or state restore resets/stops the replay before suffix input.

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart LR
  schedule[Fixed two-port BSV input schedule] --> ra[Owned pinned RetroArch process<br/>selected content and BIOS]
  ra --> bsv[RetroArch BSV playback and input driver]
  bsv --> callback[Libretro input-state callback]
  callback --> core[Glueyneo LB2 core]
  core --> output[Guest, video callback, audio callback PCM, emulated time]
  callback --> sampled[Observed sampled input masks]
  stdin[Owned process stdin<br/>state, frame and replay commands] --> ra
  ra -->|SAVE_STATE| state[Actual RetroArch state file]
  state -->|fresh-process LOAD_STATE| importer[Fresh pinned RetroArch process]
  suffix[Separate bounded BSV suffix] -->|replay command after restore| importer
  importer --> suffixCore[Restored core and callbacks]
  witness[Independent reset-prefix witness] --> compare[Compare restored continuation per policy]
  output --> compare
  sampled --> compare
  suffixCore --> compare
```

The BSV route exercises real RetroArch input handling and the loaded core. The state file is still written/read by actual RetroArch; the input replay is a separate control artifact. The separate suffix starts only after state load so the test does not rely on hidden frontend replay metadata to preserve its input stream. [CITED: RetroArch v1.22.2 `input_driver.c`, `bsvmovie.c`, and `task_save.c`](https://github.com/libretro/RetroArch/tree/v1.22.2)

### Pattern 3: Replay through the frontend, observe at the core boundary

**What:** Build a bounded, input-only BSV schedule from the approved guest-frame controls, pass it to the actual RetroArch process, and compare every observed MVS input sample against the intended P1/P2 mask schedule. Use process-local stdin for frontend state commands and frame control. Keep the replay hash/identity separate from state/media/configuration/ABI identity.

**When:** An acceptance claim requires actual frontend input delivery but keyboard/Accessibility input is not necessary to preserve the behavior being tested.

**Evidence boundary:** The mask callback proves what the loaded core received through RetroArch; route predicates and video/audio/time callbacks still prove actual frontend progression. A generated BSV file or a native-only replay alone does not pass PLAY-02 or FRONT-04.

### Recommended project structure

Keep implementation within current ownership boundaries: profile and sizes at the native MVS media contract (`include/glueyneo/glueyneo.h`, `src/instance.c`); ZIP member recognition/normalization in `src/host/mvs_archive.c`; board maps/protection and sound ROM extents in `src/mvs/mvs_bus.c` plus instance callbacks; state identity/sections in `src/instance.c`; callback frontend in `src/libretro/libretro_core.c`; narrow native, importer and frontend regressions under existing `tests/` and `tests/libretro/`. This is file-to-component guidance, not a new directory proposal.

### Pattern 1: Add a profile discriminator, not another implicit MSX special case

**What:** Normalize host media into an explicitly typed profile and validate exact role sizes/layouts before building a candidate. Include profile, configuration, role-presence and normalized bytes in media identity. Build all dependent CPU/sound/state data in a candidate and commit only after successful construction.  
**When:** Each phase adds a board/game profile whose extents or configuration differ.  
**Example:** Existing native validation is explicitly MSX-shaped; this source quote is the current contract and a migration seam, not a recommendation to copy its literal values:

```c
if ((!is_v3 && version != GN_MVS_MANIFEST_VERSION &&
     version != GN_MVS_MANIFEST_VERSION_LEGACY) ||
    profile != GN_MVS_PROFILE_MSX) {
    return GN_STATUS_UNSUPPORTED_PROFILE;
}
```

Source: [`src/instance.c:2781-2785`](src/instance.c). Keep current values verbatim in the existing header: `#define GN_MVS_MANIFEST_VERSION_LEGACY UINT32_C(1)`; `#define GN_MVS_MANIFEST_VERSION UINT32_C(2)`; `#define GN_MVS_MANIFEST_VERSION_ZOOM UINT32_C(3)`; `#define GN_MVS_PROFILE_MSX UINT32_C(0x4d53584d)`; `#define GN_MVS_LEGACY_REGIONS 6u`; `#define GN_MVS_MAX_REGIONS 7u`; `#define GN_MVS_V3_MAX_REGIONS 8u`; `#define GN_MVS_MAX_REGION_BYTES ((size_t)48u * 1024u * 1024u)`; `#define GN_MVS_MAX_MEDIA_BYTES ((size_t)64u * 1024u * 1024u)`; `#define GN_MVS_BIOS_BYTES ((size_t)0x80000u)`; `#define GN_MVS_PROGRAM_BYTES ((size_t)0x500000u)`; `#define GN_MVS_FIXED_BYTES ((size_t)0x20000u)`; `#define GN_MVS_AUDIO_PROGRAM_BYTES ((size_t)0x20000u)`; `#define GN_MVS_AUDIO_BIOS_BYTES ((size_t)0x20000u)`; `#define GN_MVS_Y_ZOOM_BYTES ((size_t)0x20000u)`; `#define GN_MVS_SAMPLES_BYTES ((size_t)0xa00000u)`; `#define GN_MVS_SPRITES_BYTES ((size_t)0x3000000u)`. [VERIFIED: `include/glueyneo/glueyneo.h:27-58`]

The role enum currently spells the eight roles exactly as follows; the final two are audio BIOS and Y-zoom, and existing enum ordinal meanings must not be silently reassigned: `GN_MVS_REGION_BIOS = 1, GN_MVS_REGION_PROGRAM, GN_MVS_REGION_FIXED, GN_MVS_REGION_AUDIO_PROGRAM, GN_MVS_REGION_SAMPLES, GN_MVS_REGION_SPRITES, GN_MVS_REGION_AUDIO_BIOS, GN_MVS_REGION_Y_ZOOM`. Layout values are `GN_MVS_LAYOUT_LINEAR = 0, GN_MVS_LAYOUT_WORD_SWAP = 1`. [VERIFIED: `include/glueyneo/glueyneo.h:237-251`]

### Pattern 2: Candidate archive selection by member identity and complete image

**What:** For each role, evaluate only pinned identity candidates (hash/length/transform), accumulate candidate matches, normalize each complete candidate set, then accept exactly one complete target image. Reject multiple complete images, role collisions, conflicting aliases, truncated input, and arithmetic overflow. Archive order and basename do not decide. Keep parsing and ROM buffers out of the deterministic core.  
**Why this boundary:** The existing importer selects by exact names only and writes a fixed 8-role MSX-shaped GNMV v3 bundle. The code's current names are quoted verbatim: `"bios.bin", "program.bin", "fixed.bin", "audio.bin", "samples.bin", "sprites.bin", "audio-bios.bin"`; `expected_size()` starts with `0x80000u, 0x500000u, 0x20000u, 0x20000u, 0xa00000u, 0x3000000u, 0x20000u, 0x20000u`. [VERIFIED: `src/host/mvs_archive.c:365-381`]

Current finite parser constants, all of which must remain intact unless planning proves a specific extension necessary, are quoted verbatim: `#define SOURCE_ENTRIES_MAX 64u`; `#define SOURCE_ZIP_MAX (96u * 1024u * 1024u)`; `#define ZIP_INPUT_MAX (64u * 1024u * 1024u)`; `#define REGION_MAX (48u * 1024u * 1024u)`; `#define OUTPUT_MAX (64u * 1024u * 1024u + 16u + SELECTED_ROLE_MAX * 12u)`; and the parser rejects `expanded > 0x800000u`, `compressed > SOURCE_ZIP_MAX`, or `expanded > 128u * 1024u * 1024u - expanded_total`. [VERIFIED: `src/host/mvs_archive.c:36-50,756-764,878-920`]

The selected importer currently writes a GNMV v3 profile `0x4d53584d` with eight roles; it checks `size_t matched[13]`. These are current in-repo values only, not a suitable assumption for LB2 candidate cardinality. [VERIFIED: `src/host/mvs_archive.c:922-975`] For a selected LB2 mode, derive a documented finite maximum from candidate identities and per-role candidate bounds; stop with an explicit limit error if exceeded. Do not broaden general all-game catalogue behavior.

### Profile resource bounds and peak-memory planning

The MAME LB2 game regions sum to 69.25 MiB; shared BIOS/audio BIOS/Y-zoom make the normalized target role bytes 70 MiB plus current GNMV descriptor overhead of 112 bytes. MAME's program region is 5 MiB, fixed/audio programs are each 128 KiB, samples are 16 MiB, and sprites 48 MiB. These values are derived from the cited ROM manifest; they are not yet native runtime capacities.

The existing public native macros quote the current profile maxima exactly: `#define GN_MVS_MAX_REGION_BYTES ((size_t)48u * 1024u * 1024u)` and `#define GN_MVS_MAX_MEDIA_BYTES ((size_t)64u * 1024u * 1024u)`. [VERIFIED: `include/glueyneo/glueyneo.h:47-48`] LB2's 48 MiB sprites role itself reaches the existing per-region ceiling, while the 70 MiB total exceeds the existing 64 MiB profile ceiling, so role-capacity and total media checks both need a profile-specific representation. Preserve explicit checked arithmetic and maintain old caps for MSX.

Known importer overhead matters: it holds caller-owned bounded ZIP inputs, the normalized output bundle, one reusable 8 MiB decompression buffer and transient zlib state; it does not retain a full expanded copy of every member. Current docs calculate the input + output + scratch subtotal at 200 MiB + 112 bytes for the present 64 MiB output. For LB2, keeping current 128 MiB combined raw-input cap and replacing output with 70 MiB yields a byte-buffer subtotal around 206 MiB +112 bytes (128+70+8); this arithmetic is not process RSS. Native replacement may briefly hold normalized output, old native image and new native image; for an existing maximum MSX image plus LB2 that subtotal is about 204 MiB +112 bytes (64+70+70), plus machine/audio/video/state buffers. [VERIFIED: `docs/mvs-media.md:203-245`]

For merged known MSX+LB2 archives, their distinct game-role bytes plus shared selected roles yield about 133.25 MiB expanded; the chosen 134 MiB selected-mode expanded-input ceiling is a rounded-up finite planning target to classify that known union. Current limits also include raw ZIP bytes of 96 MiB/archive and 128 MiB across both inputs, 64 central-directory entries/archive, 8 MiB/member and 1,024 candidate comparisons. [VERIFIED: `docs/mvs-media.md:203-224`] With 14 LB2 plus the existing 13 game identity candidates and three BIOS/board candidates, the derived worst-case comparison count is 64 × 27 + 64 × 3 = 1,920; choose that finite comparison target and require the parser to stop at the bound. Supported layouts, bounded failure behavior and peak allocations remain `[ASSUMED]` until task 09-01-02 proves them; neither cap is RSS. Retain raw/per-member limits and old-profile limits. No evidence supports removing global caps.

## Standard Stack

Use the existing C17 native core, C host importer, target-based CMake/CTest, vendored zlib for ZIP deflate, pinned YMFM for YM2610, Unity for the existing C unit suite, and the existing Libretro frontend contract. No new package is recommended. Exact current declarations include `cmake_minimum_required(VERSION 3.20)`, `#define ZLIB_VERSION "1.3.2"`, and `#define UNITY_VERSION_MAJOR    2`, `#define UNITY_VERSION_MINOR    7`, `#define UNITY_VERSION_BUILD    0`. [VERIFIED: `CMakeLists.txt:1`] [VERIFIED: `third_party/zlib/zlib.h:44`] [VERIFIED: `third_party/unity/src/unity.h:12-14`] YMFM provenance states “upstream revision `81aec25ccbb98f4873a255f7551ac4dadac59b4a` (reviewed 2026-10-07).” [VERIFIED: `third_party/ymfm/NOTICE.md:3`] Unity provenance states “Pin: b6763fbd9cedfacaa89e2ad9fd00d615a234e355.” [VERIFIED: `third_party/unity/PROVENANCE.md:3-5`] This phase does not change pins.

| Existing component | Purpose | Planning use |
|---|---|---|
| C17 core | board/profile, CPU/bus, sound, state | Extend profile contracts in-place without frontend/filesystem/device dependencies. |
| `src/host/mvs_archive.c` | bounded host ZIP reader and GNMV normalization | Add LB2 role candidates/ambiguity handling while preserving selected and legacy paths. |
| vendored zlib | ZIP DEFLATE | Reuse; check every declared and accumulated length before expansion. |
| pinned YMFM | YM2610 emulation | Reuse existing backend; distinguish ROM-map/profile extent changes from chip implementation changes. |
| Unity + CTest | native contract and regression tests | Add narrow deterministic profile/media/state regressions. Do not run them in this research step. |
| existing Libretro core + RetroArch observer | callback submission and actual frontend behavior | Implementation evidence only; do not launch here. |

### Package Legitimacy Audit

No external packages are added or recommended; package legitimacy gate is not triggered.

**Version verification:** The versions/pins above were read from this checkout. This phase should not update them absent a separate evidence-backed decision.

## Selected Media Manifest

The pinned MAME ROM set is named `lastbld2` and explicitly described as “MVS AND AES VERSION (later revision)”; the source identifies ID-0243, NGM-2430/NGH-2430, PROGBK1, and CHA512Y. Treat this named later revision as the selected target. [CITED: MAME `neogeo.cpp`, pinned definition](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L8452-L8474)

The following 14 game members total 69.25 MiB (`0x45,400,000` bytes). MAME and FBNeo manifests at the pinned revisions agree on names, lengths, CRC-32, and SHA-1. Those checksums are emulator-source metadata, not a claim about the user's private bytes, provenance, or redistribution rights. Word-swapped P images form a 5 MiB program role; S/M are linear; four V files concatenate into 16 MiB samples; six C files form 48 MiB even/odd sprite lanes. [CITED: MAME `neogeo.cpp` pinned definition](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L8452-L8474) [CITED: FBNeo `d_neogeo.cpp` pinned manifest](https://github.com/finalburnneo/FBNeo/blob/14b0051398ff173f73ba0dba304c55db68f17582/src/burn/drv/neogeo/d_neogeo.cpp#L7321-L7339)

| Role / load | Member | Bytes | CRC-32 | SHA-1 |
|---|---|---:|---|---|
| Program, word-swap offset 0 | `243-pg1.p1` | `0x100000` | `af1e6554` | `bd8526f60c2472937728a5d933fbd19d899f2cba` |
| Program, word-swap offset `0x100000` | `243-pg2.sp2` | `0x400000` | `add4a30b` | `7db62564db49fe0218cbb35b119d62582a24d658` |
| Fixed, linear | `243-s1.s1` | `0x020000` | `c9cd2298` | `a9a18b5347f9dbe29a2ccb63fd4c8fd19537bf8b` |
| Audio program, linear | `243-m1.m1` | `0x020000` | `acf12d10` | `6e6b98cc1fa44f24a5168877559b0055e6957b60` |
| Samples, linear at 0 | `243-v1.v1` | `0x400000` | `f7ee6fbb` | `55137bcabeeb590e40a9b8a7c07dd106e4d12a90` |
| Samples, linear at `0x400000` | `243-v2.v2` | `0x400000` | `aa9e4df6` | `a0b91f63e2552a8ad9e0d1af00e2c38288637161` |
| Samples, linear at `0x800000` | `243-v3.v3` | `0x400000` | `4ac750b2` | `585a154acc67bd84ea5b944686b78ed082b768d9` |
| Samples, linear at `0xc00000` | `243-v4.v4` | `0x400000` | `f5c64ba6` | `2eac455def8c27090862cc042f65a3a8aad88283` |
| Sprites, even lane at 0 | `243-c1.c1` | `0x800000` | `5839444d` | `0616921c4cce20422563578bd0e806d359508599` |
| Sprites, odd lane at 1 | `243-c2.c2` | `0x800000` | `dd087428` | `ca27fdb60425664956a18c021ea465f452fb1527` |
| Sprites, even lane at `0x1000000` | `243-c3.c3` | `0x800000` | `6054cbe0` | `ec2f65e9c930250ee25fd064ee5ae76a7a9c61d9` |
| Sprites, odd lane at `0x1000001` | `243-c4.c4` | `0x800000` | `8bd2a9d2` | `0935df65cd2b0891a708bcc0f1c188148058d4b5` |
| Sprites, even lane at `0x2000000` | `243-c5.c5` | `0x800000` | `6a503dcf` | `23241b16d7e20f923d41186b29487ab922c7f530` |
| Sprites, odd lane at `0x2000001` | `243-c6.c6` | `0x800000` | `ec9c36d0` | `e145e9e359000dda6e1dfe95a996bc6d29cfca21` |

MAME supplies shared BIOS/audio BIOS/Y-zoom members (`sp-s2.sp1`, `sm1.sm1`, `000-lo.lo`) with lengths 0x80000, 0x20000, 0x20000. Thus the candidate normalized role image totals 70 MiB plus 112 bytes of the current GNMV header/role descriptors. This is a layout target derived from the pinned manifest, not yet an implementation format or admitted image. [CITED: MAME `neogeo.cpp` pinned common macros and LB2 definition](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L2304-L2310) [CITED: MAME Y-zoom region](https://github.com/mamedev/mame/blob/31e52312c59e4d60d70235118bcbccd220f5232e/src/mame/snk/neogeo.cpp#L2368-L2370)

