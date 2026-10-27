<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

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
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| FRONT-01 | A user of the pinned actual RetroArch configuration can save and restore the existing bounded playable machine through libretro serialization, with continuation and buffer-size behavior matching the supported native contract. | Native capacity is loaded-content-bound; adapter callbacks are currently stubs. Plan direct GNST payload support plus an actual RetroArch transaction oracle comparing the resumed guest effects, raw frames, exact core PCM, and deterministic timing. |
| FRONT-02 | A user of that frontend can retain supported backup RAM across content restart, while the exposed save-memory buffer remains valid for the frontend's retention period across successful and rejected state loads. | Existing MVS backup RAM is a retained 65,536-byte allocation; expose it through the libretro pointer/size calls without mirroring. Exercise actual frontend restart and same-pointer lifetime through accepted/rejected state operations. |
| FRONT-03 | A frontend user can identify and exercise full historical-SRAM restoration and the frontend's explicit current-SRAM-preservation setting as distinct policies, with exact-continuation and disk-write guarantees stated separately. | Pinned RetroArch preserves existing RAM around state load/undo only when the option requests it and its backup allocation succeeds. Verify both policies, writeback and fresh restart; document raw SRAM versus GNSV and the distinct guarantee limits. |
</phase_requirements>

# Phase 06: RetroArch continuation and save policies — Research

**Researched:** 2026-10-27
**Domain:** C17 libretro adapter, pinned RetroArch state/SRAM operations, macOS local frontend automation
**Confidence:** MEDIUM

## Summary

The core already has a complete native state contract for the bounded MVS profile, but the libretro adapter currently opts out of serialization and memory exposure. Query the loaded native image for its exact capacity after successful content load; pass native GNST bytes directly as the libretro payload. For the selected MVS image, derive that capacity from its loaded memory extents and checked Z80/YM state sizes. Do not treat the public sound fixture's measured 224,113-byte size as a general constant. [VERIFIED: src/instance.c:3929-3954; docs/native-state.md:31,111-117; src/libretro/libretro_core.c:721-745]

The frontend memory contract is independently implementable: expose the existing MVS backup allocation through RETRO_MEMORY_SAVE_RAM and retain its address for the frontend's lifetime. The source-reviewed RetroArch pin supports a bounded operation matrix: state save/load/undo with autosave_interval=0 and ordinary startup/exit writeback, then a separate nonzero-interval autosave/restart run without state restore/undo or unsynchronized external writes. Pinned source does not show the autosave lock protecting restore or undo copies, so combined threaded autosave and state mutation is not qualified. [CITED: pinned libretro header, lines 8581-8724](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h#L8581-L8724); [CITED: pinned RetroArch runloop, lines 7364-7435](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c#L7364-L7435); [CITED: pinned RetroArch state load and undo code](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c#L1032-L1099)

**Primary recommendation:** Implement the adapter against the existing native state and retained MVS SRAM seams, add fast callback contracts, then add an opt-in actual-frontend transaction mode to the existing RetroArch automation. Keep native witness, actual frontend, public fixture and private MVS-scene evidence distinct. Do not add dependencies, a second state envelope, generic GUI framework, mirrored SRAM or human UAT.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Libretro state callbacks and size | Frontend adapter | Native state API | Adapter translates frontend calls; native API owns validation, capacity and commit. |
| SAVE_RAM exposure and pointer lifetime | Frontend adapter | Existing MVS instance allocation | Frontend receives the retained mutable allocation directly; native ownership must remain explicit. |
| SRAM file load/autosave and RASTATE container | RetroArch | Adapter callbacks | Frontend owns its container and raw SRAM paths; the core receives only the raw GNST payload. |
| Exact continuation oracle | Test harness | Native fresh-instance witness | Actual frontend creates the saved payload and runs the continuation; independent witness checks effects and exact core outputs. |
| Local automation and test admission | Existing smoke harness / CTest | Host OS | Reuse existing UI/key and process safety seams, with fail-closed host capability checks. |

## Standard Stack

### Core

| Component | Version / identity | Purpose | Why standard |
|-----------|---------------------|---------|--------------|
| Owned C core and libretro adapter | C17, current workstream revision | Native emulation and frontend callbacks | Project states, “C17, target-based CMake, CTest and a small pinned Unity dependency remain initial defaults; prove actual platform support.” [VERIFIED: AGENTS.md:7-13] |
| libretro API | Existing pinned vendored header; upstream pin 2b96a82bd8479bb3547d271e1eefadc82dd2161e | Callback and memory contracts | Defines serialize size/buffer behavior and memory IDs. [CITED: pinned libretro header](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h#L8581-L8724) |
| RetroArch | 1.22.2, upstream commit 69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576 | Actual frontend transactions | Locked frontend pin; use matching source and independently record executable digest/build during qualification. [CITED: pinned RetroArch source](https://github.com/libretro/RetroArch/tree/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576) |
| Build and tests | CMake, CTest, existing Unity target | Compile adapter and fast contract tests | Existing target-based workflow; no new dependency required. [VERIFIED: CMakeLists.txt:637-665; AGENTS.md:7,18] |

### Supporting

| Component | Purpose | When to use |
|-----------|---------|-------------|
| Existing Python smoke harness | Isolated frontend launch, input, artifact and process checks | Extend for opt-in state/SRAM transactions after reviewing existing CLI and preflight. [VERIFIED: tests/libretro/retroarch_smoke.py:1894-1965,2577-2585] |
| Existing MVS save guest and native process witness | Causal A/B SRAM writes and fresh-process consumption | Use for public fixture persistence; keep private scene evidence separate. [VERIFIED: tests/fixture/public_save_guest.c:73-165; tests/sdk/save_process.c] |
| Existing observation hooks | Input order, guest cycles and audio/frame counts | Use as alignment data; add only narrowly missing raw-frame, restore and exact core-PCM evidence. [VERIFIED: src/libretro/libretro_core.c:51-134,198-240,582-665] |

No package installation is planned. The phase adds no runtime or test dependency.

## Architecture Patterns

### State payload path

~~~mermaid
flowchart LR
  UI[RetroArch local UI / saved state] --> RA[Pinned RetroArch]
  RA -->|libretro state callbacks| AD[Glueyneo libretro adapter]
  AD -->|exact GNST bytes| N[Native state API]
  N -->|validated capture / staged restore| AD
  AD -->|raw core payload| RA
  RA -->|RASTATE MEM block| W[Bounded test extractor]
  W -->|actual payload + observed future inputs| NW[Fresh native witness]
  NW --> CMP[Guest effects + raw frames + core PCM + emulated timing]
  AD -->|same retained MVS allocation| RAM[RetroArch SAVE_RAM load / autosave / writeback]
~~~

The diagram describes the required evidence path, not a new generic architecture. RetroArch owns RASTATE framing; the production core sees GNST only. The bounded helper extracts just the payload required for the native witness. [CITED: pinned RetroArch state load/save source](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c#L342-L434)

### Pattern 1: Content-bound native capacity

After successful supported load, ask the native instance for its capacity and cache it for the loaded content lifetime. The source of truth supports diagnostic and MVS MSX images; the older public fixture profile has a different identity and remains unsupported. Return the cached capacity through reset, capture-blocking faults and restore; clear it on unload or content replacement. For serialization, honor the pinned header's minimum buffer rule, write exactly the advertised size, and pass exact logical length to native restore. [VERIFIED: src/instance.c:3929-3954; docs/native-state.md:31-33; src/libretro/libretro_core.c:721-733] [CITED: libretro header size/buffer contract](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h#L8581-L8615)

The profile identifiers are defined verbatim as “#define GN_PROFILE_DIAGNOSTIC UINT32_C(1)” and “#define GN_PROFILE_PUBLIC_FIXTURE UINT32_C(0x50554246)”. [VERIFIED: include/glueyneo/glueyneo.h:24-26] Native MVS support is the separate GN_MVS_PROFILE_MSX branch in the opened capacity implementation; preserve that existing admitted profile rather than inferring support from the public fixture label. [VERIFIED: src/instance.c:3944-3953]

### Pattern 2: Retained conventional SRAM

Expose the instance's existing MVS backup RAM allocation directly. The source definition is “#define GN_MVS_SAVE_RAM_BYTES ((size_t)0x10000u)”; the allocation stores that extent at load. [VERIFIED: src/instance.c:57,2856-2858] This is 65,536 bytes. Return no memory for unsupported IDs or unavailable content. Test that the address and extent remain unchanged through reset, state load, rejected load and undo, and quiesce frontend access before freeing on unload/replacement. Keep direct frontend raw-memory writes visible to guest reads and snapshots without a mirror import step. [CITED: libretro SAVE_RAM contract](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h#L499-L510)

### Pattern 3: Separate state and autosave runs

Run load/undo policy checks under autosave_interval=0, which disables periodic autosave while retaining normal startup/exit file loading and writeback. Run periodic autosave/restart separately with a nonzero interval and no state restore/undo. This follows the pinned runloop lock around core_run and the absence of that lock around core_unserialize and undo SRAM copies; recheck relevant compile-time conditions against the actual binary during execution. [CITED: pinned RetroArch config](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.cfg#L984-L1002), [runloop](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c#L7364-L7435), [state load and undo](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c#L184-L278)

### Don't Hand-Roll

| Problem | Don't build | Use instead | Why |
|---------|-------------|-------------|-----|
| GNST encoding and validation | Adapter-side second parser, envelope or rollback codec | Existing native capacity/capture/restore API | Native code already owns bounds, validation, staging and atomic guest commit. |
| Frontend state-file format | Production RASTATE parser or generic state framework | RetroArch's own save/load, plus a bounded test-only MEM-block extractor | Frontend owns its container; test helper needs only the actual core payload. |
| SRAM visibility | Mutable shadow copy or second authoritative writer | Existing retained 64 KiB MVS allocation | Mirrors can miss writes made through the retained frontend pointer. |
| UI automation | New generic controller or network control dependency | Existing local UI/key controls in smoke harness | Scope is one pinned local host workflow. |
| Core PCM / video identity | Screenshot or device-output approximation | Existing callback seam plus narrow opt-in exact-output digest | Screenshots and transformed device audio cannot establish raw frames or exact core PCM. |

### Common Pitfalls

1. **Using fixture length as a universal state size.** The measured 224,113-byte public sound fixture is a one-input/source measurement, not an MVS constant. Query the successfully loaded image's native capacity. [VERIFIED: docs/native-state.md:111-117]
2. **Enabling state for GNFX because another public profile is supported.** The adapter's GNFX path selects GN_PROFILE_PUBLIC_FIXTURE; native state capacity admits only diagnostic and MVS MSX identities. Preserve GNFX's false/zero opt-out. [VERIFIED: src/libretro/libretro_core.c:500-506; src/instance.c:3929-3954]
3. **Calling existing smoke a SRAM pass.** It explicitly launches with --sram-mode=noload-nosave. Add actual load/writeback/restart paths; do not reuse this mode as persistence evidence. [VERIFIED: tests/libretro/retroarch_smoke.py:2581-2585]
4. **Claiming autosave plus restore is safe from pointer retention alone.** The worker reads the raw pointer while runloop locking is shown around core_run, but source review did not find the shared lock around restore/undo. Keep those run classes separate. [CITED: pinned save worker](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/save.c#L70-L148), [runloop and state code](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c#L7364-L7435)
5. **Calling frontend audio exact core PCM.** Prove the capture path using a known signal, a native comparison and a deliberate mutation; include no device queue or host-pacing data as emulated time. [VERIFIED: AGENTS.md:8,12-13; CONTEXT.md D6-11]
6. **Overstating SRAM preservation.** The frontend preservation path depends on allocation success; ordinary behavior is not a guarantee under allocation failure. Raw SAVE_RAM and native GNSV have different ownership, validation and durability guarantees. [CITED: pinned RetroArch load/undo policy](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c#L1032-L1099)

## Code Examples

Existing adapter behavior, copied verbatim, is:

~~~c
size_t retro_serialize_size(void) { return 0u; }

bool retro_serialize(void *data, size_t len) {
    (void)data;
    (void)len;
    return false;
}

bool retro_unserialize(const void *data, size_t len) {
    (void)data;
    (void)len;
    return false;
}
~~~

The literal return values are “size_t retro_serialize_size(void) { return 0u; }”, “bool retro_serialize(void *data, size_t len) { (void)data; (void)len; return false; }” and “bool retro_unserialize(const void *data, size_t len) { (void)data; (void)len; return false; }”. Replace these opt-outs only after successful supported-content load by querying/caching the native capacity and delegating payload capture/restore. Preserve false/zero for unsupported or unloaded content; do not map one fixture's measured length into this return. [VERIFIED: src/libretro/libretro_core.c:721-733]

## Environment Availability

| Dependency / capability | Required by | Available here | Version / observation | Planning action |
|-------------------------|-------------|----------------|-----------------------|-----------------|
| RetroArch application | Actual pinned state/SRAM transactions | Yes | Local application reports 1.22.2 and executable SHA matches the checked-in smoke expectation; no transaction campaign was launched. [VERIFIED: tests/libretro/retroarch_smoke.py:31-36; local read-only bundle/hash probe] | Before execution, recheck executable, bundle ID and digest; record build identity. |
| CMake, CTest, Ninja | Adapter build and tests | Yes | CMake 4.4.3, CTest 4.4.3, Ninja 1.13.2 | Use the existing owned-debug preset. |
| Python | Existing frontend harness | Yes | Python 3.14.4 | Use existing system runtime; no module installation. |
| macOS UI automation | Local UI/key control | Partially known | osascript and Swift are present. Accessibility permission and key-posting permission were not established. | Fail-closed preflight must confirm required local automation rights before opening the frontend. |
| Process-list preflight | Prevent stacked frontend launches | Unavailable in this session | pgrep returned “Cannot get process list”; ps was denied. Existing helper treats nonstandard pgrep failure as unsafe. | Require successful enumeration before launch; otherwise mark actual frontend check blocked on this host and use a host where the existing preflight succeeds. |
| Existing private MVS input | Separate local continuation scenario | Available by existing local path | Not opened or exercised during this research task. | Keep it private and run only through the existing documented local qualification path. |

The installed smoke script checks RetroArch 1.22.2, bundle identifier com.libretro.dist.RetroArch and a pinned executable SHA; its source values are “EXPECTED_VERSION = "1.22.2"”, “EXPECTED_EXECUTABLE_SHA256 = ("ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65")” and “EXPECTED_BUNDLE_IDENTIFIER = "com.libretro.dist.RetroArch"”. [VERIFIED: tests/libretro/retroarch_smoke.py:31-36] The host process-list restriction is an observed availability blocker for this session, not a result from starting RetroArch. No emulator campaign was launched.

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | Existing CMake/CTest/Unity; existing Python smoke and native process witnesses |
| Config | CMakePresets.json; adapter test targets in CMakeLists.txt |
| Quick run command | <code>cmake --build --preset owned-debug</code><br><code>ctest --preset owned-debug --no-tests=error --output-on-failure -R '^(libretro_callback|libretro_audio_contract)$'</code> |
| Full suite command | <code>ctest --preset owned-debug --no-tests=error --output-on-failure</code> |

These are existing build/test paths. The quick tests are useful adapter regression coverage but do not prove actual frontend transactions. [VERIFIED: CMakeLists.txt:637-665,1543-1551; tests/libretro/callback_harness.c:454-608]

### Phase Requirements → Test Map

| Requirement / roadmap criterion | Behavior to prove | Test type | Automated command | Current status |
|-------------------------------|-------------------|-----------|-------------------|----------------|
| FRONT-01 / criterion 1 | Actual state save/load at frame-call boundaries; content-bound size; below/at/above buffer behavior; post-load guest effects, raw frames, exact core PCM and deterministic cycles match independent native continuation. | Adapter contract + actual frontend + native witness | Existing callback CTest; new MVS adapter CTest command: <code>ctest --preset owned-debug --no-tests=error --output-on-failure -R '^libretro_mvs_state_contract$'</code> **TO IMPLEMENT AND REGISTER**. New opt-in local frontend transaction mode in existing smoke harness: **TO IMPLEMENT; current CLI does not support it**. | New coverage missing. Instrumented observation must be transparent and retain a production-core smoke. |
| FRONT-02 / criterion 2 | Startup raw SAVE_RAM load, external pointer write visibility, save/writeback, process exit and fresh restart guest consumption; same pointer/extent through successful and rejected state operations. | Adapter callback + actual frontend restart | New CTest selector <code>ctest --preset owned-debug --no-tests=error --output-on-failure -R '^libretro_mvs_save_ram_contract$'</code> **TO IMPLEMENT AND REGISTER**; actual transaction mode **TO IMPLEMENT**. | Current frontend smoke disables SRAM; no pass claimed. |
| FRONT-03 / criterion 3 | SRAM A/B values; state load and undo under each named policy; distinguish exact historical continuation, later raw disk write and restart result; periodic autosave as separate nonzero-interval run. | Actual frontend transaction | Extend existing smoke harness with the explicit matrix and failure controls; command and CLI options **TO IMPLEMENT after checking current parser**. | No frontend policy transaction currently exists. |
| Criterion 4 | Native GNST vs RASTATE file distinction; raw core frame/audio evidence vs displayed/device-queued output; separate public fixture/private scene claim scope and exact frontend config identity. | Actual frontend + bounded extractor + native witness + documentation checks | Extend existing smoke/observation tooling; verify original tests with existing CTest suite. | Fresh-load replay is not actual state load/undo evidence. |

### Intended test tiers and gates

1. **Fast callback tier:** Extend callback harness with MVS state size, unsupported/unloaded behavior, null/short/exact/oversized buffers, exact native length, rejected payload continuation, SAVE_RAM ID/extent and pointer stability. Keep existing GNFX opt-out assertions, adding explicit supported-MVS assertions. Register named CTests fail-closed so an absent selector is an error, not a silent skip. Reuse native rejection coverage instead of repeating every native campaign. [VERIFIED: tests/libretro/callback_harness.c:553-608; CMakeLists.txt:637-665]
2. **Causal actual-frontend tier:** Extend existing smoke to save/load and undo through local UI controls, compare actual RASTATE core payload in a bounded helper against a fresh native witness, and include observed input/cycle alignment, raw video and exact core PCM. Add negative controls for omitted/swallowed restore, wrong SRAM setting and missing/wrong save. Frontend success text, screenshots, nonzero frame count and roundtrip bytes alone are not acceptance.
3. **Persistence tier:** Reuse original public save guest for A→B writes, frontend startup/readback/writeback, process exit, genuinely fresh frontend restart and guest read before guest initialization can mask missing data. Test ordinary exit writeback with autosave disabled; separately prove nonzero-interval periodic save with an observable change before exit. Never route raw SRAM through native receipt/ACK assertions.
4. **Private continuation tier:** Use the existing selected local MVS scene and documented local state qualification command; keep private inputs and outputs outside Git/CI. This confirms the scene only, not broader frontend/platform support.
5. **Actual host preflight:** Fail closed on mismatched executable/core/config or failed process enumeration; verify UI/key automation rights, software-video route, isolated directories and relevant frontend config/build conditionals. A host preflight failure is recorded as blocked/unknown for this tier, not silently replaced with an adapter test.
6. **Human UAT:** Zero required human checks. UI actions and evidence extraction are automated; missing host rights or capabilities are explicit preflight blockers, not manual acceptance.

Existing current commands for the narrow callback baseline are:

~~~sh
cmake --build --preset owned-debug
ctest --preset owned-debug --no-tests=error --output-on-failure -R '^(libretro_callback|libretro_audio_contract)$'
~~~

New state/SRAM contract tests and the actual transaction mode are **to implement**, not runnable commands. Do not use the existing smoke invocation's noload-nosave mode as SRAM evidence. [VERIFIED: tests/libretro/retroarch_smoke.py:2583-2585]

## Project Constraints (from AGENTS.md)

- Keep the owned core in C17, target-based CMake/CTest, and preserve the frontend/filesystem/audio-device/graphics/network/secret/host-clock boundary. The source states, “C17, target-based CMake, CTest and a small pinned Unity dependency remain initial defaults; prove actual platform support.” Use opaque per-instance ownership and explicit buffers/errors. [VERIFIED: AGENTS.md:7-13]
- Keep hardware time distinct from host pacing; preserve original slowdown unless a separately named option changes it. [VERIFIED: AGENTS.md:11-13]
- Keep durable saves, emulator state, replay and ABI versions separate; require evidence for actual continuation and isolation. [VERIFIED: AGENTS.md:13]
- Use pinned primary sources, name claim limits and oracle ancestry; pair behavior with automated tests and docs; preserve failures and unknowns. [VERIFIED: AGENTS.md:17-21]
- Do not add speculative dependencies/frameworks; any reused dependency or copied helper needs license/provenance and ownership treatment. [VERIFIED: AGENTS.md:9-11]
- Keep ROMs, BIOS, private states/captures and private outputs outside Git and public CI. No commercial media redistribution without established rights; hashes identify bytes but do not establish rights. [VERIFIED: AGENTS.md:38-42]
- Do not print secrets or publish personal paths, emails, machine IDs or private URLs. [VERIFIED: AGENTS.md:40-42]
- Respect the GSD pause after planning and at named workflow boundaries; this internal research pass feeds the explicitly authorized plan-phase step, which must pause before execution. [VERIFIED: AGENTS.md:25-30]

## Security Domain

Security enforcement is enabled, with ASVS level 1. The settings appear verbatim as “"security_enforcement": true” and “"security_asvs_level": 1”. This phase changes no authentication, sessions, authorization or cryptography; the relevant controls are bounded state input, checked lengths/overflow, fail-closed unsupported-profile and process preflight behavior, isolated local outputs, and no private media in repository/CI. [VERIFIED: .planning/config.json:48-49; AGENTS.md:17-20,38-42]

| ASVS category | Applies | Control for this phase |
|----------------|---------|------------------------|
| V2 Authentication | No | No auth surface. |
| V3 Session Management | No | No session tokens/cookies. |
| V4 Access Control | Limited | OS permission and process safety preflight for local UI automation; no new access-control system. |
| V5 Input Validation | Yes | Delegate GNST schema validation to native restore; bound any RASTATE MEM extraction; check callback length/null/overflow; reject unsupported profile. |
| V6 Cryptography | No new cryptographic operation | Existing SHA values bind artifacts but do not prove media rights or state authenticity. |

## Assumptions Log

| # | Claim | Section | Risk if wrong |
|---|-------|---------|---------------|
| — | None promoted to fact. Actual binary transaction behavior, OS automation permissions, frontend retained-pointer teardown order and opt-in exact output observer are explicit execution checks, not assumed passes. | Environment / Validation | Resolve by fail-closed planning checks and evidence; do not weaken requirements. |

## Open Questions

| Research question | Planning disposition | Linked execution check and criterion | Runtime outcome |
|---|---|---|---|
| Does the installed packaged binary follow the inspected source on the required UI load/undo route and compile-time conditionals? | RESOLVED FOR PLANNING: implementation validation assigned to 06-03-01 and 06-04-01. | 06-03-01 checks exact binary/core/config/build identity and causal public-state continuation; 06-04-01 requires both actual A/B policy load/undo/writeback/fresh-restart routes. | UNKNOWN: the local app version/hash matches the existing smoke expectation, but no transaction campaign was run. Source inspection does not qualify the binary. |
| Can the execution host safely enumerate running processes and post local UI/key input? | RESOLVED FOR PLANNING: fail-closed host validation assigned to 06-03-01/02. | 06-03-01 requires successful process/UI/key preflight before launch; 06-03-02 proves denied/unknown rights or failed enumeration launch no child. Actual rows stay blocked if required access is unavailable. | BLOCKED for process enumeration in the research session; UI/key permission remains UNKNOWN. No safe-launch pass is asserted. |
| Can exact raw-frame and core-PCM output be observed without altering the production core path? | RESOLVED FOR PLANNING: observation implementation and validation assigned to 06-03-01/02. | 06-03-01 registers libretro_frontend_observer and requires byte-identical forwarding/guest/cycle equality plus a production-core smoke; 06-03-02 requires known-signal/native comparisons and deliberate pixel/PCM/input/cycle/load mutations to fail their intended assertions. | UNKNOWN: the narrow opt-in seam and its transparency/exact-output evidence remain to implement and execute. |
| What is the frontend's actual retained-pointer quiescence point during teardown/replacement? | RESOLVED FOR PLANNING: lifetime validation assigned to 06-02-01/02 and 06-04-01. | 06-02-01/02 require original pointer/extent retention across success/rejection/reset/policy copies and a modeled quiescent endpoint; 06-04-01 separately records actual frontend load/undo/stop/deinit access ordering and holds no raw access across teardown. If ordering cannot be demonstrated, reopen only the concrete lifetime decision per D6-05/D6-13. | UNKNOWN: adapter retention checks do not establish actual frontend ordering, and no runtime lifetime pass is asserted. |

Every question has an explicit planning disposition and execution owner. These dispositions resolve planning responsibility only; the runtime outcomes above remain unknown/blocked until the linked checks supply evidence.

## Sources

### Primary repository sources

- AGENTS.md, PROJECT.md, METHODOLOGY.md and the active workstream documents listed by Phase 06 CONTEXT.md; current contracts own scope. [VERIFIED: files opened during research]
- Native capacity and exact restore contract: src/instance.c:3929-3954,4063-4068; docs/native-state.md:29-33.
- Adapter serialization/memory stubs and GNFX profile mapping: src/libretro/libretro_core.c:500-506,721-745; include/glueyneo/glueyneo.h:24-26.
- Retained MVS SRAM allocation: src/instance.c:57,2851-2858; public save guest: tests/fixture/public_save_guest.c:73-165.
- Existing smoke config and safety checks: tests/libretro/retroarch_smoke.py:31-36,1894-1965,2577-2585.
- Existing callback/test wiring: tests/libretro/callback_harness.c:454-608; CMakeLists.txt:637-665,1543-1551.

### Pinned upstream primary sources

- [libretro-common header, commit 2b96a82bd8479bb3547d271e1eefadc82dd2161e](https://github.com/libretro/libretro-common/blob/2b96a82bd8479bb3547d271e1eefadc82dd2161e/include/libretro.h) — serialized-size, buffer and memory contracts.
- [RetroArch state code, commit 69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c) — RASTATE payload, state load, SRAM overwrite policy and undo-load.
- [RetroArch save code, same commit](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/save.c) — retained pointer, autosave worker and raw RAM load/write.
- [RetroArch runloop, same commit](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c), [main loop](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.c) and [example config](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.cfg) — run ordering, deinit writeback and autosave configuration. These sources are not proof of packaged-binary behavior; inspect relevant build conditionals during actual run.

## Metadata

**Confidence breakdown:**
- Native API and adapter gap: HIGH — directly read repository source and current contract docs.
- Pinned frontend semantics: MEDIUM — official exact-commit source was inspected, but actual packaged binary transaction behavior remains untested.
- Host automation availability: MEDIUM — executable/tool presence and process-list restriction were probed; UI permissions and transaction route remain unknown.
- Implementation sequencing: HIGH — follows locked Phase 06 decisions and existing seams.

**Research date:** 2026-10-27
**Valid until:** Recheck on any adapter, native-state, libretro-header, RetroArch-pin or host-automation change.
