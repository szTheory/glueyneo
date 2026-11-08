# Phase 09: Last Blade 2 and safe progress - Context

**Gathered:** 2026-11-08
**Status:** Ready to replan Plan 09-05 for lower-friction input

<domain>
## Phase Boundary

Support the selected Last Blade 2 ZIP through the existing ordinary RetroArch
ZIP/BIOS route using a genuine Last Blade 2 machine profile. Prove a bounded P1
route from title/start through character selection into the first active match,
then save and restore a supported live-match position across a fresh RetroArch
process. Keep the selected Metal Slug X profile, prior loading/progress
contracts, and per-instance isolation usable. This phase owns LOAD-02, PLAY-02,
FRONT-04, and STATE-05.

The approved ROADMAP says Phase 09 has no phase dependency and uses the ZIP/BIOS
loader already in the repository. Phase 08 remains incomplete: its latest
current-source RetroArch attempt faulted before its scene cases, and the owner
deferred further Phase 08 campaigns. Phase 09 may proceed independently, but
must not treat older Phase 08 runs or the incomplete current receipt as
acceptance. No Phase 08 campaign or GUI activity was run during this
discussion.
</domain>

<decisions>
## Implementation Decisions

The user selected all proposed discussion areas and explicitly requested
specialist fan-out, adversarial comparison, and application of a coherent
recommendation. The decisions below are delegated recommendations, not
verbatim user answers.

### Bounded P1 match route

- **D9-01:** Use a deterministic route through title/start, character
  selection, and the first active match. Exercise P1 movement, at least one
  attack, and clean input release; stop after a controlled first exchange. A
  KO, round result, or full-game completion is not required. Pick a fixed P1
  character, opponent, and input sequence during research/planning for
  repeatability; do not imply roster or stage coverage.

### Representative match sound

- **D9-02:** The bounded actual-RetroArch route should capture sustained
  in-match music plus at least one P1-triggered action or impact sound. A
  matched route that omits the action should help distinguish the action sound
  from the evolving music bed. Treat PCM delivered to RetroArch's audio
  callback as evidence of generated/submitted core audio; it does not prove
  physical playback, listener perception, all effects, or full sample-bank
  coverage.

### Fresh-process progress

- **D9-03:** Capture one state in the first active match after a short
  controlled P1 sequence, with input neutral and a completed-frame boundary.
  Exit and relaunch the same pinned RetroArch/core with the same content,
  firmware, and configuration; restore through RetroArch and replay a fixed
  input suffix. Compare the restored guest and subsequent guest, video, audio
  callback PCM, and emulated-time behavior against an independent witness.
  Preserve the existing historical-SRAM and preserve-current-SRAM policies as
  separate outcomes; disable periodic autosave during state operations. This
  is continuation evidence, not crash durability or the game's own save-game
  feature.

### Media identity and compatibility

- **D9-04:** Keep the supported Last Blade 2 target to the selected, explicitly
  identified revision. Accept verified renamed members and unambiguous extra
  revisions as required by LOAD-02. A merged archive is unambiguous only when
  pinned member identity yields one complete normalized target image; reject
  competing complete images and conflicting role candidates explicitly. Do
  not choose by ZIP order or archive basename, and do not add a general
  revision catalogue or selection UI.
- **D9-05:** Keep title/board, normalized media, configuration, state, replay,
  durable-save, and public ABI identities distinct. Reject a wrong-game or
  incompatible restore without mutating the live machine. Preserve valid older
  snapshots and existing MSX/GNFX/GNMV routes under their current contracts;
  never relabel old state or disable serialization to conceal a gap.

### Offline sequencing while actual frontend access is deferred

- **D9-06 (2026-11-07):** Complete useful offline work without restarting the
  computer or terminal or repeating the unchanged keyboard-event preflight.
  Record Plan 09-03's already-finished implementation, generated controls,
  builds/tests and review as offline plan completion only; FRONT-04 and Phase
  09 remain incomplete. Execute Plan 09-04 as offline documentation, privacy
  and source-bound receipt-validator work using generated clean/known-bad
  evidence only. Put refreshed current-source Task-01 route/audio, actual
  fresh-process continuation and both SRAM policies in separately named Plan
  09-05 after the user explicitly resumes live acceptance and keyboard-event
  plus display/input access are available. Preserve every actual criterion,
  failed/stale receipt, Phase 08 GUIHOLD and Phase 10's dependency on both
  phases. Use the executor's explicit offline wave filter; never fall through
  to live checks from offline completion. The approximate 1–2 week wait is a
  reminder, not a timer, polling loop, recurring retry or permission renewal.
  Keep the host-pacing seed unstarted and outside the active milestone unless
  separately scoped and approved.

- **D9-07 (2026-11-08):** For the remaining frontend qualification, prefer
  deterministic simulated game controls and process-local commands wherever
  they preserve the behavior being claimed. Keep the actual pinned RetroArch
  process, content/BIOS route, state-file save/load across distinct processes,
  both SRAM policies, independent continuation witness, and guest/video/audio
  callback/emulated-time comparisons. Do not replace `FRONT-04` with a native
  core-only run, generated receipt, or optional Metal Slug X feedback.
  Research and prove a simulated input path through the actual RetroArch/core
  route before choosing its mechanism; existing core-side sampled replay does
  not by itself prove that RetroArch received the same controls. Reuse
  process-local RetroArch stdin commands for supported state operations. Do
  not make OS Accessibility permission changes or foreground focus part of
  the routine route when a simulated path preserves the claim. If no
  equivalent input path can be established, state the exact evidence that
  needs one bounded manual action and ask before requiring it. This supersedes
  D9-06 and Plan 09-05's keyboard-event/display-access prerequisite only where
  that prerequisite exists to inject gameplay controls; D9-06's no-retry and
  phase-boundary rules remain. This decision does not itself pass the input
  route or authorize a new phase.

### The agent's discretion

- Research and planning choose the repeatable fighter/opponent, P1 actions,
  frame/cycle bounds, and output thresholds that demonstrate D9-01 and D9-02.
  Keep the acceptance oracle semantic and bounded; no every-fighter/stage,
  round-win, or physical-audibility claim is implied.
- Research the exact selected media metadata, profile extents, bus/protection
  behavior, sound path, and existing API/state seams before implementation.
  Pinned MAME/FBNeo metadata is a layout/reference-emulator oracle, not proof
  of supplied bytes or original hardware behavior.
- The current shared archive parser and native APIs are MSX-shaped. Prefer the
  existing C host-side parser and concrete profile-specific bounds; keep ZIP,
  BIOS, filesystem, and frontend dependencies outside the deterministic core.
  Preserve checked ownership, candidate atomicity, old profile behavior, and
  the small dependency tree. Add no dependency or public ABI/state-format break
  without evidence that the current contracts cannot express the profile.
- The exact private Last Blade 2 payload remains unverified. Validate it only
  in the authorized implementation workflow; keep commercial media, BIOS,
  saves, and derived captures outside Git and public CI.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Active scope and current handoff

- `.planning/PROJECT.md` — current product, engineering, evidence, and privacy
  contracts.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md` —
  approved LOAD-02, PLAY-02, FRONT-04, and STATE-05 wording and current
  constraints.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md` — Phase 09
  goal, success criteria, and current no-dependency relationship to Phase 08.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` — Phase 08 is
  still executing and incomplete; do not mistake its deferred, failed, or
  older-source outcomes for Phase 09 evidence.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-CONTEXT.md`
  — Phase 08 archive, BIOS, identity, error, and existing progress decisions
  that Phase 09 must preserve.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md`
  — current-source ZIP/BIOS attempt and the explicit Phase 08 pause.
- `AGENTS.md` — project-wide preference for deterministic simulated input and
  avoiding recurring Accessibility and foreground-control requirements.

### Research provenance and decision history

- `.planning/preparation/README.md` — evidence index and source policy.
- `.planning/preparation/DECISIONS.md` — PREP-D-02/04/21/23/24 on cartridge
  scope, owned architecture, bounded inputs, canonical state, and media/state
  identity.
- `.planning/preparation/2026-10-30-zip-profile-discovery.md` — pinned MAME
  and FBNeo layout evidence, Last Blade 2 profile hypothesis, resource estimate,
  and implementation unknowns; these are not hardware or gameplay results.
- `.planning/preparation/2026-10-30-gaming-scope-review.md` — player goal,
  bounded gameplay proposal, unknowns, and evidence limits.

### Runtime and progress contracts

- `docs/mvs-media.md` — normalized MVS media roles and ownership.
- `docs/audio-contract.md` — native PCM ownership and the limits of callback
  evidence versus physical audio playback.
- `docs/frontend-continuation.md` — RetroArch state capture/restore and the
  distinct historical-SRAM and preserve-current-SRAM outcomes.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-05-PLAN.md`
  — current actual-acceptance criteria and the input prerequisite that must be
  revised before execution.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-03-CHECKPOINT.md`
  — previous access failure, current input-strategy review, and the stale
  scene-contract documentation discrepancy.
- `docs/native-state.md` — native state identity, validation, and atomic restore
  contract.
- `docs/state-inventory.md` — guest versus host/rebuild/observation state
  inventory.
- `docs/native-save.md` — separate native durable-save contract and receipt
  ownership.

### Existing implementation and test seams

- `include/glueyneo/glueyneo.h` — current MSX profile constants, MVS extents,
  and public resource limits.
- `src/host/mvs_archive.c` and `tools/mvs/mvs_import.c` — bounded host-side ZIP
  normalization and importer consumer.
- `src/instance.c` and `src/mvs/mvs_bus.c` — native MVS admission, MSX
  protection and banking, media/state identity, and runtime bus behavior.
- `src/libretro/libretro_core.c` — RetroArch ZIP handoff, profile admission,
  SRAM interface, and state serialization.
- `tests/mvs/test_mvs.c` and `tests/libretro/state_safety.c` — existing MVS
  admission, failure atomicity, and state-safety regression seams.
- `tests/libretro/retroarch_smoke.py` and `tools/mvs/frontend_replay.py` —
  actual-frontend and bounded replay evidence tools; neither alone proves a
  fresh-process Last Blade 2 route.
- `https://docs.libretro.com/development/retroarch/network-control-interface/`
  — primary RetroArch control-interface documentation; a candidate reference
  for research, not proof that the pinned local frontend supports a suitable
  deterministic input path.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- `src/host/mvs_archive.c` provides bounded ZIP parsing, CRC/decompression,
  normalization, error reporting, and allocation instrumentation for the CLI
  importer and Libretro adapter.
- Native MVS admission stages a candidate before replacing the live image;
  state capture/restore already has explicit profile/media/configuration
  identity and staged validation.
- The Libretro adapter already negotiates whole ZIP handoff, locates BIOS
  candidates, exposes raw SAVE_RAM, and maps RetroArch state APIs to native
  continuation. The exact Phase 08 route remains unaccepted.
- `tests/libretro/retroarch_smoke.py` currently preflights macOS keyboard-event
  posting, uses `HeldMVSKeys`/CoreGraphics to drive the frontend, and focuses
  RetroArch for gameplay input. Its private stdin pipe already sends supported
  RetroArch state commands. The preflight checks existing access; it does not
  request or change OS permissions.
- `tools/mvs/frontend_replay.py` replays deterministic input against the core
  for a witness. That is useful evidence but is not yet a demonstrated way to
  send controls through the pinned RetroArch input path.
- Existing MVS tests, Libretro state-safety tests, RetroArch smoke tooling, and
  bounded replay tooling can be extended rather than replaced.

### Established Patterns

- Owned runtime remains C17 by default, with explicit lengths, byte order,
  ownership, resource ceilings, deterministic emulated time, and per-instance
  state. The existing private C++14 audio exception does not expand here.
- Archive storage identity is separate from normalized content identity;
  media, firmware, profile, state, replay, save, and ABI compatibility are not
  interchangeable.
- Frontend raw SAVE_RAM is distinct from native durable-save receipts and from
  SRAM bytes included in a historical state. RetroArch's preserve-current
  setting yields a deliberate hybrid state, not exact historical continuation.
- Public synthetic inputs support recurring tests; exact commercial media and
  derived outputs stay local. Actual frontend claims require actual RetroArch
  evidence.

### Integration Points and Risks

- `GN_MVS_PROFILE_MSX` is currently hardcoded in native admission, protection,
  state/save compatibility, and Libretro loading. Last Blade 2 must receive a
  genuine board/title path without changing the selected MSX behavior.
- The current normalizer, public header, and native loader cap media at 64 MiB
  and model MSX's 10 MiB sample region. The pinned public Last Blade 2 layout
  implies 16 MiB of samples and an estimated 70 MiB normalized image with the
  currently selected board data. Verify the exact target and peak coexistence
  before setting checked profile-specific limits; do not globally remove caps.
- State capacity and compatibility are tied to the loaded image. Fresh-process
  RetroArch restore is new Phase 09 evidence; current continuation contracts
  and prior actual-frontend evidence cover MSX only.
- Current STATE and Phase 08 SUMMARY report an unresolved current-source MVS
  guest fault before Phase 08 scene cases. It is not evidence of a Last Blade 2
  defect, and the Phase 08 owner stop remains in force.
- Plan 09-05's human gate currently couples gameplay controls to keyboard-event
  access and display/focus ownership. Replan that gate so the actual frontend
  save/load and continuation claims stay intact while the input transport is
  investigated separately. `docs/frontend-continuation.md` also contains a
  stale private-scene-contract prerequisite that the current Plan 09-05 says
  is unnecessary; reconcile that documentation before acceptance.

</code_context>

<specifics>
## Specific Ideas

- The player path remains ordinary RetroArch Load Content with a supported ZIP
  and the documented BIOS archive; no GNMV conversion is a player prerequisite.
- Demonstrate match audio with game music and one P1-generated action sound;
  do not require a broad sound survey or listener confirmation in this phase.
- Save during the active match after input release, then restore through a
  fresh RetroArch process with the same exact content, firmware, core, and
  configuration.
- The test's value is user-progress safety: the saved match must continue
  correctly after a frontend restart under each documented SRAM policy. It is
  not a general playability survey or a reason to repeatedly change computer
  Accessibility settings. A one-time manual action is a fallback only after
  the specific evidence it adds and the absence of an equivalent simulated
  path are established.
- No keyboard preflight or RetroArch launch has been run since the owner said
  access changed. The new state of that permission and the deterministic
  RetroArch input route are both currently unverified.
- No Last Blade 2 runtime, game/BIOS inspection, tests, or frontend session was
  performed during this discussion.
</specifics>

<deferred>
## Deferred Ideas

- A KO/round-result requirement, full-game completion, every fighter or stage,
  P2 play, and a general multi-revision game catalogue remain outside this
  bounded route.
- Physical-audibility claims, original-silicon fidelity, broad platform
  qualification, a new durable-save system, and generalized save migration
  remain outside this phase.
- Optional Metal Slug X manual feedback remains separate from Last Blade 2
  `FRONT-04`; it cannot substitute for the Last Blade 2 fresh-process evidence.

</deferred>

---

*Phase: 09-last-blade-2-and-safe-progress*
*Context gathered: 2026-11-08*
