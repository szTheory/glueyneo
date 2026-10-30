# Phase 06: RetroArch continuation and save policies - Context

**Gathered:** 2026-10-27
**Status:** Discussion decisions captured; ready for planning. No Phase 06 implementation or runtime qualification performed.

<domain>
## Phase Boundary

Users of an explicitly pinned actual RetroArch configuration can resume the
existing bounded playable machine and retain modeled MVS backup RAM, with
historical-SRAM restoration and current-SRAM preservation tested separately.
Phase 06 owns FRONT-01–03 and the four Phase 06 roadmap success criteria;
approved requirement text and acceptance interpretation remain unchanged.

Phase 04 native continuation and Phase 05 native persistence are accepted at
their recorded identities. This phase exercises those capabilities through a
different consumer; it does not recreate their codecs, ACK protocol, disk
writer or unchanged qualification campaigns. The Phase 05 original 105/106
regression and affected 2/2 manifest repair remain distinct historical results.
Phase 07 owns AUD-02/03, release-wide rights inventory reconciliation, installed
examples and actual source/package delivery. No release occurs in discussion.

No new games, BIOSes, board profiles, memory cards, rewind, run-ahead, netplay,
general migration, GUI, dependencies or broad platform/hardware claims are added.
</domain>

<decisions>
## Implementation Decisions

The user requested discussion of all relevant choices, independent breadth and
depth, primary sources, adversarial synthesis and automatic adoption of coherent
recommendations. These are delegated decisions, not individually answered
interview questions. Three read-only specialist reviews covered the state
adapter, actual SRAM policies/synchronization and causal frontend evidence;
the orchestrator reconciled their conflicts. Automatic advancement stays off.

### Native state through libretro

- **D6-01:** Use the existing GNST native bytes directly as the libretro core
  payload. RetroArch owns its RASTATE file container; add no second adapter
  envelope, serializer, compression dependency or parallel compatibility gate.
  Support only native-admitted profiles actually reachable through the adapter.
  Use the original MVS GNMV/save guest for public playable state/SRAM evidence.
  The older GNFX `GN_PROFILE_PUBLIC_FIXTURE` tracer is distinct: its native
  state path currently remains unsupported. Preserve that honest opt-out rather
  than claim all public fixtures have state support or expand native schemas
  solely to remove it. Native diagnostic support alone does not prove an actual
  RetroArch diagnostic-content route.
- **D6-02:** Establish the exact content-bound native capacity after successful
  supported load and keep `retro_serialize_size()` fixed until unload/content
  replacement, including after reset, restore and a later capture-blocking
  fault. Do not return zero merely because the current machine cannot capture.
  No global fixed maximum is established by one fixture's measured length.
  `retro_serialize` rejects null/undersized buffers, accepts capacity at least
  the advertised size and writes exactly that payload; excess capacity remains
  untouched. `retro_unserialize` requires the exact logical GNST length and
  rejects truncation/trailing bytes. Specify unloaded/unsupported and invalid
  argument behavior and verify it against the pinned header and frontend.
- **D6-03:** Capture immediately after a healthy supported load/reset and between
  completed `retro_run` calls, including supported STOP boundaries. Never tick
  the guest, poll input, submit video/audio or read host time to capture/restore.
  Reuse native fault/eligibility checks and its single-caller contract. State
  operations do not rewind displayed frames, device queues or frontend input
  replay position; identify and control future sampled input separately.
- **D6-04:** Delegate complete validation, staging and atomic guest commit to the
  native restore API. Add only adapter-specific precondition/lifecycle checks;
  no permissive duplicate GNST parser or best-effort live rollback. Rejected
  input leaves subsequent guest/video/PCM/time continuation and retained memory
  usable and unchanged. Successful restore preserves destination bindings and
  SRAM backing while restoring historical guest bytes. Snapshot, replay,
  durable-save, public-ABI, package and frontend-container identities remain
  separate. Do not assert same-session-only, incomplete, endian/platform or
  variable-size serialization quirks as substitutes for evidence.

### Conventional SAVE_RAM and the two SRAM policies

- **D6-05:** Expose only the modeled 65,536-byte MVS backup RAM through
  `RETRO_MEMORY_SAVE_RAM`; unsupported memory IDs, unloaded content and paths
  without that medium return NULL/0. Prefer a small private adapter-to-core
  view of the existing retained allocation. Do not expose a new public mutable
  native-memory API or copy SRAM into a mirror that can miss external writes
  without a demonstrated need. Keep the same pointer and extent throughout
  the frontend retention period, including reset, successful/rejected loads
  and undo operations. Teardown/replacement must respect frontend quiescence;
  do not free storage while a retained consumer can access it.
- **D6-06:** Frontend startup loads and raw-memory policy copies bypass guest
  store hooks. Their bytes must be visible to subsequent guest reads, snapshots
  and frontend writeback without a reset, delayed mirror import or game-specific
  checksum rule. Keep this conventional adapter instance's persistence path
  distinct from native scope/export/receipt/ACK ownership. Never invent an ACK,
  clean durable baseline or disk-completion assertion from a pointer read,
  state load, file existence or frontend success message. No native host writer
  runs beside RetroArch as a second authoritative writer.
- **D6-07:** Explicitly pin `block_sram_overwrite=false` for the exact historical
  continuation baseline: the snapshot restores its SRAM along with the rest
  of the guest. Separately exercise `block_sram_overwrite=true`: the frontend
  retains current SRAM while restoring other guest state, creating a deliberate
  hybrid whose output need not match historical continuation. Preserve the
  frontend's option/name; add no competing core option or blanket protection
  promise. The preservation path depends on frontend allocation success;
  document its observed normal-path scope and upstream allocation-failure limit.
- **D6-08:** Exercise load and undo-load with distinct guest-written SRAM A/B
  values under both settings, then observe later conventional disk writeback
  and fresh restart. Undo-load changes machine history and applies the SRAM
  policy; undo-save restores a previous state file and is a distinct operation.
  Make these distinctions visible in the evidence and user guidance. Neither
  mode protects every newer disk save or supplies native stale-ACK safety,
  strict malformed raw-save rejection, ordered native commits or crash-atomic
  durability. Raw frontend SRAM files are not GNSV envelopes; import/export
  interchange with native durable files is not promised.

### Actual frontend configuration and causal evidence

- **D6-09:** Start from stock RetroArch 1.22.2, upstream commit
  `69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576`, the current pinned libretro header
  and the existing software-video host route. Record the actual executable
  digest/build identity, core, fixture/media, configuration and relevant
  environment during execution; a version string alone is insufficient.
  Use isolated save/state/config directories and local UI/key controls, without
  touching the user's ordinary frontend files or adding a network controller.
  **Supported operation matrix:** qualify state/load/undo under both SRAM
  policies with `autosave_interval=0` and ordinary startup/exit writeback enabled.
  Separately qualify periodic autosave and restart with a nonzero interval during
  ordinary execution and no state restore/undo or unsynchronized external writes.
  Source review found locking around `core_run`, but no corresponding autosave
  locking in `core_unserialize`, load callbacks or undo SRAM copies. Concurrent
  threaded autosave plus restore/undo is therefore outside the supported matrix
  for this pin. A passing run cannot prove that race safe. This is an explicit
  configuration limit, not proof of combined-operation safety. If acceptance
  actually requires the combined operation, reopen this concrete frontend
  decision through GSD; do not silently mark separate routes as that proof,
  repeatedly run GUI campaigns, or add a lock the frontend does not share.
- **D6-10:** Require complementary evidence layers: fast adapter/callback seams
  for buffer/ownership/error semantics; actual pinned RetroArch transactions
  for container/load/undo/file/restart policy; separate local selected-MVS-scene
  continuation. A harness does not become actual frontend evidence. Source
  inspection is not binary qualification. Extend the existing smoke/replay,
  native state/save witnesses and opt-in observers; no new evidence framework
  or general frontend controller is justified. The existing smoke's
  `--sram-mode=noload-nosave` must not be reused as passing SRAM evidence.
- **D6-11:** Demonstrate actual frontend state save/load and independently detect
  a swallowed or wrong-boundary load. Reuse the captured sampled-input order,
  emulated cycles, frame/audio counts and an actual saved core payload restored
  into a fresh native witness. Compare meaningful post-restore guest effects,
  raw video, exact core PCM and deterministic timing for identical future inputs.
  Parse only the necessary pinned RASTATE MEM block in a bounded test helper;
  the production core receives GNST, not whole frontend files. Prefer a small
  opt-in callback digest extension to existing observations if raw video is
  otherwise unavailable. Validate that any frontend WAV tap really preserves
  core PCM through a known-signal/native comparison and a deliberate mutation;
  transformed/device audio cannot satisfy exact core PCM. Record an observer
  or forwarding wrapper's identity and prove transparent forwarding; keep a
  production-core smoke so instrumented success does not qualify different
  shipping bytes. Frontend replay metadata can change/cancel input playback on
  state load; align comparisons to observed guest input and completed frame
  boundaries rather than wall-clock sleeps or screenshot numbers.
- **D6-12:** Use the existing immutable original MVS save guest for guest write
  A/B → actual frontend file path → process exit → genuinely fresh frontend
  restart → guest consumption before new initialization can mask missing data.
  Separately exercise periodic autosave with a bounded, observable file change
  before exit, rather than count only exit writeback as autosave evidence.
  Check external raw-memory writes at a quiescent seam and show resulting guest
  behavior. Add controls for missing/wrong save, omitted/swallowed restore and
  incorrect SRAM policy at their intended assertions; a crash, timeout, nonzero
  frame, silent PCM, UI message or roundtrip blob is insufficient. The private
  game scene extends continuation only; it need not invent a game-save feature.

### Safety, cost and convergence

- **D6-13:** Cover size from pre-run through run/reset/restore/fault/unload,
  below/at/above serialize buffers, exact/truncated/trailing and incompatible
  state inputs, and representative malformed/nested/OOM rejection through the
  adapter. Reuse accepted native cases rather than repeat every native campaign.
  Hold the original SAVE_RAM pointer through successful and rejected restores,
  verify its extent/bytes and usable guest continuation, and exercise both
  policy copies. Pointer stability and data-race freedom are separate claims;
  prove the tested host's access ordering and retention/teardown path. Do not
  make a concurrent reader/writer test itself invoke undefined behavior as a
  substitute for a synchronization proof. Arbitrary malicious RASTATE-file
  hardening in RetroArch is outside the core parser claim.
- **D6-14:** Reuse C17, target-scoped CMake/CTest/Unity, existing local SDK/playable
  verification and suitable existing CI lanes. Automate machine-observable UAT
  with zero required human checks; plan each prohibition with explicit
  `verification: test` and named wired enforcement when applicable. Public
  fixture seam/process checks recur in CI; actual frontend work uses an
  available capable host, not an invented universal GUI runner. Keep private
  inputs/outputs local. Bound per-invocation execution, subprocesses, memory,
  files and output; serialize checks that rebuild shared outputs and measure
  cost before adding lanes. No new runtime or test dependency is justified.
- **D6-15:** Bind claims to exact relevant source/input/core/frontend/config
  identities. Document the operation matrix, policy semantics, raw SRAM versus
  GNSV, GNST versus RASTATE, observed build/platform and queued-output limits in
  their owning current contracts; update stale unsupported adapter tests and
  instructions with the behavior. Preserve failures, skips and unknowns.
  Phase-specific fixture/source provenance must cover changed material; the
  known release-wide eleven-path inventory repair remains Phase 07 work before
  publication. Do not turn document checks into gameplay, durability or silicon
  evidence, or use historical receipts to qualify changed source.
- **D6-16:** Finish this phase when FRONT-01–03 and all four roadmap criteria have
  current, directly mapped automated evidence for the explicit supported
  configuration matrix and the installed required verification/review gates
  are satisfied. Preserve Phase 04/05 acceptance; reopen only affected checks
  after relevant implementation, input, environment or criterion changes or a
  concrete regression. Administrative continuity edits do not reopen runtime
  campaigns or justify a verifier solely to refresh fingerprints. Reconcile
  current findings before proposing gaps; repair and review coherent in-scope
  defects inside the authorized step. Repeated failed fixes trigger a changed
  hypothesis or installed debug escalation, not another unchanged plan. Keep
  actual blockers open and narrow. No lifetime run counters, per-run permission
  machinery, artificial manual labeling or expanding acceptance denominator.
  Discussion ends after this synthesis; pause before planning and every later
  named GSD step.

### Agent discretion, confidence and reopening

Exact private helper names, cache placement, test cases/seeds, bounded file-reader
layout, callback digest mechanics, task-completion handshakes and measured
resource bounds belong to research/planning. Prefer existing retained SRAM over
a mirror; any alternative must prove equal external-write visibility and
lifetime without weakening native ownership. Copied helpers still require
immutable provenance, notices and ownership; no broad frontend source import.

Confidence is high in the pinned API/source contracts and policy distinctions;
actual packaged-binary behavior, transparent raw-output observation and
retention/teardown ordering remain implementation/evidence needs. A different
frontend binary, inability to obtain a safe retained view, failure to observe
actual load causally, an unresolvable required autosave overlap, or failure of
the existing private scene's continuation reopens the affected decision. Do not
weaken requirements or silently replace the frontend pin to get a green result.
No unresolved user preference remains after delegated synthesis; these technical
questions do not constitute runtime passes.
</decisions>

<canonical_refs>
## Canonical References

Downstream agents MUST read current scope and the applicable references below.
Historical discussions are decisions/provenance, not current implementation status.

### Current scope and accepted native inputs

- `AGENTS.md`, `.planning/PROJECT.md` and `.planning/METHODOLOGY.md` — boundaries,
  relevant-role synthesis, dependency preference, automated acceptance and pauses.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` — active position.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md` and
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md` — FRONT-01–03,
  four Phase 06 criteria, exclusions and unique phase ownership.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-CONTEXT.md`,
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-VERIFICATION.md`
  and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-UAT.md`
  — native continuation decisions and accepted evidence/reopening conditions.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-CONTEXT.md`,
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-VERIFICATION.md`
  and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-UAT.md`
  — native ownership/host protocol, accepted scope and automation disposition.
- `.planning/preparation/README.md`, `.planning/preparation/DECISIONS.md`,
  `.planning/preparation/2026-10-25-continuation-persistence-direction.md` and
  `.planning/preparation/2026-10-25-continuation-frontend-research.md` — dated
  decision provenance and upstream observations; current contracts supersede them.

### Runtime and existing test integration

- `src/libretro/libretro_core.c`, `third_party/libretro/libretro.h` and
  `third_party/libretro/NOTICE.md` — current stubs and pinned API/license.
- `include/glueyneo/glueyneo.h`, `src/instance.c` and `src/sdk_private.h` —
  native state/save APIs, retained allocations and private integration seams.
- `docs/native-state.md`, `docs/native-save.md`, `docs/state-inventory.md`,
  `docs/audio-contract.md`, `docs/ownership-and-errors.md` and `docs/testing.md`
  — current payload/ownership/output/test contracts.
- `tests/libretro/callback_harness.c`, `tests/libretro/retroarch_smoke.py`,
  `tests/libretro/test_retroarch_smoke.py`, `tests/libretro/test_frontend_replay.py`
  and `tools/mvs/frontend_replay.py` — callback, actual-frontend and replay seams;
  current fresh-load replay is not state-load evidence.
- `tests/fixture/public_save_guest.c`, `tests/fixture/public_sound_guest.c`,
  `tests/fixture/rights-manifest.json` and `tests/fixture/ORACLE.md` — original
  guests, redistribution provenance and emulator-only oracle limits.
- `tests/sdk/test_state.c`, `tests/sdk/state_process.c`,
  `tests/sdk/test_save.c`, `tests/sdk/save_process.c` and
  `tests/sdk/test_save_process.py` — reusable independent/native/process witnesses.
- `CMakeLists.txt`, `CMakePresets.json`, `tools/verify_sdk.py`,
  `tools/verify_playable.py` and `.github/workflows/ci.yml` — existing verification
  and CI entrypoints; extend proportionately.

### External primary sources inspected 2026-10-27

These describe the pinned implementations, not original hardware or a fresh
executable test. Pin/digest the actual binary independently during execution.

- [Pinned libretro header](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h)
  — loaded-content size and serialize-buffer contract; vendored copy is available.
- [Pinned RetroArch state code](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c)
  — exact core payload length inside RASTATE, SRAM policy, load and undo distinction.
- [Pinned RetroArch save code](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/save.c)
  — retained pointer, startup raw copies, periodic comparison/writeback and locks.
- [Pinned runloop](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c),
  [main loop](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.c),
  [command dispatch](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/command.c)
  and [example config](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.cfg)
  — run/task ordering and defaults; no shared autosave lock identified around
  restore/undo. Recheck relevant build conditionals for the actual binary.

The orchestrator's raw-header web fetch failed; the unchanged local header and
notice supplied that contract. One attempted `core.c` URL was unavailable;
the relevant wrapper was located in the pinned `runloop.c`. Failed fetches are
not evidence. No dependency or frontend revision was changed.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- Native GNST capture emits exact loaded-image capacity and restore copies SRAM
  in place after staging; no new state codec is needed.
- Phase 05's original MVS save guest and fresh-process witnesses supply causal
  SRAM values and guest consumption; GNFX is a separate older tracer.
- Callback harness/native comparison, actual RetroArch smoke, frontend replay,
  input/timing observations and audio capture can support focused additions.

### Established Patterns

- Opaque instances, deterministic guest time, caller buffers, private chip
  interfaces, staged validation, retained backing and test-only fault controls.
- Native receipts and checked host commits have stronger guarantees than raw
  SAVE_RAM. Do not route raw frontend copies through false clean/ACK assertions.
- Public original fixtures recur; private scene captures and payloads stay local.

### Integration Points and Current Gaps

- The adapter currently returns zero serialization size, false for state calls
  and NULL/0 for memory; callback tests explicitly assert that old opt-out.
- No production raw SRAM accessor exists. A private view is needed; test-only
  address getters are not a production API.
- Current actual frontend smoke disables SRAM, and fresh-load callback replay
  does not exercise state load/undo. Existing timing/input observation lacks raw
  video and explicit restore events; add only the narrow missing observation.
- Pinned source exposes a threaded-autosave/restore synchronization limit.
  Allocation lifetime alone does not fix it; retain the explicit operation matrix.
</code_context>

<specifics>
## Specific Ideas

Decisive policy example: save state with SRAM A, let the guest write B, load A,
then undo-load. With preservation off, guest SRAM follows the restored history;
with preservation on, current SRAM remains while other state changes. Inspect
later frontend writeback and fresh guest reads separately from exact continuation.

The user's concern about going in circles is addressed by a fixed acceptance
scope, native capability reuse, targeted causal controls and durable reopening
rules. Do not promise a perfect one-shot implementation; resolve demonstrated
defects inside the authorized step and stop after its actual acceptance boundary.
</specifics>

<deferred>
## Deferred Ideas

- Phase 07: AUD-02/03, release-wide inventory reconciliation and actual SDK
  source/package/examples delivery. Do not turn the known global inventory
  failure into repeated Phase 06 runtime work or publish through it.
- Beyond this phase: new profiles/memory cards, cross-version migrations,
  serializer/database/controller frameworks, native mutable-memory API,
  arbitrary concurrent raw writes, device-queue rollback, universal crash/power
  durability and broader host/frontend qualification.
- A frontend patch/new pin for simultaneous threaded autosave and restore is
  not allocated here. Reopen only if that combination becomes an actual required
  operation; do not represent the supported separate routes as its proof.

No matching todos, prior Phase 06 context, SPEC, plans or interrupted checkpoint
existed at initialization. No new requirement was added.
</deferred>

---

*Phase: 06-retroarch-continuation-and-save-policies*
*Context gathered: 2026-10-27*
