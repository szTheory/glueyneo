# Phase 04: Native playable continuation - Research

**Researched:** 2026-10-25

**Domain:** Canonical machine snapshots, emulation continuation, bounded native C APIs
**Confidence:** HIGH on native ownership/API guidance; MEDIUM on complete nested chip-state validation and staging cost until exercised.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

The user selected all four discussion areas, requested independent breadth/depth
and primary-source research with an adversarial synthesis, and directed us to
automatically follow the coherent recommendations. The decisions below are that
synthesis, not a claim of implemented behavior. Three read-only specialist
reviews covered capture/state, API/compatibility and hostile import; the
security reviewer also challenged the combined policy.

#### Capture boundaries and complete machine state

- **P04-C-01:** Support capture between non-overlapping calls on a healthy loaded
  instance after successful load/reset and ordinary raw-budget or frame
  execution returns. Include normal main-CPU STOP. Preserve main-instruction
  overshoot, frame carry, secondary-chip microstate and pending events exactly;
  do not require every chip to be idle or advance anything to find a convenient
  boundary. Read-only queries and rejected calls that leave the machine
  unchanged do not invalidate an otherwise eligible boundary.
- **P04-C-02:** Reject capture from guest-faulted or runtime/device-fault-latched
  machines, unloaded instances, active execution and callbacks. Do not infer
  eligibility solely from `gn_status`: the raw path can report `GN_RUN_FAULT`
  with `GN_STATUS_OK`. Never reset, tick chips, poll host input or emit output
  to make capture succeed. Keep the existing one-caller-per-instance contract;
  this adds no lock-based reentrancy or mid-call capture feature.

#### Rejection diagnostics, nested safety and atomic commit

- **P04-C-14:** Return stable machine-readable reason categories, with a bounded
  optional caller-owned detail record identifying section/field and byte offset
  when meaningful. Distinguish invalid calls/unloaded or uncapturable state,
  insufficient output capacity, malformed/truncated/oversized data, unsupported
  format/state ancestry, media/profile/configuration/behavior mismatch, semantic
  field failure, allocation failure and internal failure. Preserve existing
  public enum/ABI values when extending the API. Provide safe static explanatory
  text as convenience, not a text-parsing contract or process-global last-error
  buffer. Never echo guest bytes, host pointers, paths or attacker strings.
  Define deterministic validation precedence without promising every possible
  error in one call.
- **P04-C-15:** Validate the outer structure with overflow-safe remaining-length
  checks and fixed profile/schema limits before allocating or entering nested
  codecs. Then validate exact nested lengths/consumption, enums, booleans,
  selectors, decoder states, ranges and cross-field relations before commit.
  Reject duplicate/missing/unknown required components and noncanonical reserved
  values. Allocate from trusted bounded requirements, not arbitrary imported
  counts. Bound input size, staging memory and work per import; choose measured
  limits during research rather than arbitrary lifetime run counts.
- **P04-C-16:** The private Z80 struct restore and ymfm traversal are reusable
  seams, not qualified hostile-input parsers. Validate Z80 control state against
  the pinned decoder's admissible states and relations, not merely a maximum
  integer. Reject invalid YM enums/ranges and truncated/extended nested payloads;
  require a reader that reports exhaustion and exact consumption rather than
  relying on ymfm's zero-on-exhaustion behavior. Include wrapper timer/busy/
  clock state as well as chip state. Keep any dependency changes narrow, pinned,
  licensed and documented; a C rewrite is not a milestone prerequisite.
- **P04-C-17:** Stage all decoded guest state, reconstruction and fallible
  allocations privately; only commit after complete validation. Staging may use
  private callbacks bound solely to staging state, never live bindings or host
  output callbacks. Design commit to have no fallible work or guest execution.
  Preserve destination host ownership and required memory lifetimes; keep the
  backup-RAM backing address stable on successful state restores as groundwork
  for Phase 06. Do not reuse whole-image swap/free blindly. On rejection,
  subsequent guest output/time/state, host ownership and all retained addresses
  remain unchanged. Phase 05 supplies actual ACK semantics and tests; this
  separation does not qualify them early.
- **P04-C-18:** Cover staging allocation failures including nested chip C
  allocation and C++ `new`/vector paths, not only the current outer test
  allocator. Exercise partial construction/cleanup and faulted-target recovery.
  Keep the public allocation surface unchanged unless a real integrator need
  appears. Never implement live mutation followed by best-effort rollback as
  the public rejection guarantee.

#### Evidence and limits carried into planning

- **P04-C-19:** Plan the earliest useful automated checks for all five owned
  requirements: unchanged-machine capture, exact uninterrupted-versus-restored
  guest/video/PCM/time comparisons, distinguishable interleaved/concurrent
  instances, actual new processes, repeated restore and negative controls that
  deliberately omit meaningful state. Include raw overshoot/frame carry,
  STOP/pending interrupts, banked sound, calendar/watchdog and nonzero timer/
  filter phases. A control passes only when the intended observation assertion
  detects its fault; round-trip bytes, silence, crashes or timeouts are not
  sufficient continuation evidence.
- **P04-C-20:** Reuse existing bounded mutation/minimization and CTest/local-CI
  patterns for nested hostile inputs, lengths, semantic relations, mismatches
  and OOM. After rejection compare continuation against an independent witness
  and check retained addresses/ownership, not just a return code or state hash.
  Use rights-audited original public fixtures in recurring CI and separate local
  evidence for the existing private MVS scene. Keep private payloads/captures
  outside Git, logs and public artifacts. Target zero mandatory human UAT.
  These prove this emulator's continuation, not silicon accuracy, device queue
  rollback, host disk durability or gameplay performance.

### Agent discretion and reopening conditions

Choose concrete additive function/type names, error-record layout, canonical
byte order/section layout, hash implementation/provenance, private staging and
cache reconstruction, test seeds and measured per-invocation bounds. Keep
owned code C17 and the approved private-interface ymfm C++ exception isolated.
Do not add dependencies or frameworks without a demonstrated gap and full
ownership/license/transitive-cost review. No further user approval is needed
for routine choices within these decisions during an authorized later step.

Confidence is high in the boundary/ownership/API policy and medium in complete
chip-state validation and staging cost until exercised. Reopen through the
installed workflow if complete nontrivial Z80/YM restoration cannot be made
safe, ordinary raw-call capture cannot preserve required microstate, successful
commit cannot retain required memory addresses, or a measured state-size/real
consumer need overturns contiguous buffers. Surface the narrow blocker; do not
silently weaken playable continuation, hide a failed test or add a new game.

### Deferred Ideas (OUT OF SCOPE)

- Phase 05: native ACK/epoch protocol, ordered host save writer and crash/fault
  evidence. Phase 04 preserves their ownership boundary without qualifying them.
- Phase 06: actual RetroArch serialization, retained SAVE_RAM/external-write
  behavior, fixed container padding and historical/current-SRAM policies.
- Phase 07: compiled end-user examples, public-source packaging/release gates
  and selected AUD-02/03 repairs.
- Beyond current scope: streaming state API, migrations, full cross-platform
  exchange matrix, compression/frameworks, rewind/netplay, new games and hardware
  profiles. Revisit only for a concrete need and separately allocated work.

No pending todos matched this phase.
No new milestone requirement was added.

- **P04-C-03:** Restore a validated known-good snapshot into a matching loaded
  instance, including a fresh instance and, where the full commit safely
  replaces faulted guest state, the same faulted instance. Clear superseded
  guest fault latches only during successful commit. If recovery cannot safely
  replace all affected state, reject explicitly without executing or repairing
  the target as a side effect; retain its prior fault state on rejection.
- **P04-C-04:** Inventory every owned and imported field by its effect on future
  behavior: canonical guest state, immutable media/configuration, safely
  reconstructible data, host binding/ownership, or observation-only diagnostics.
  Include CPU STOP/IRQ state, mutable memory, input latches, protection/banks,
  video access/raster/animation state, watchdog/calendar, sound banks/RAM/latches,
  Z80 decoder state, YM2610 state plus wrapper deadlines/remainders, and PCM
  phase/filter history. Counters whose overflow or value affects later results
  belong in continuation even if called diagnostic. Document any intentionally
  reset observation-only history and its public observation semantics. Rebind
  host addresses/callbacks to the destination; exclude immutable ROM bytes,
  caller output buffers, active sinks and already queued host device output.

#### Native integrator workflow and buffer ownership

- **P04-C-05:** Use caller-owned contiguous byte buffers for capture and restore.
  The core retains no transfer-buffer pointer after return and performs no file,
  stream, device or network I/O. Keep size query, capture and restore a compact
  additive C interface. No library-owned blob/release pair, stream callback API,
  public allocator callback or generic serialization framework is justified.
- **P04-C-06:** Expose a side-effect-free content-bound maximum available after
  successful load, stable through reset/restore until content replacement or
  unload, and report the exact payload length on successful capture. Prefer
  fixed component sizes and deterministic offsets where practical. A host can
  allocate/reuse one buffer at the maximum. Capture rejects insufficient
  capacity before writing a partial payload or changing the machine. Specify
  all output/count behavior on other errors; no failed call returns a usable
  snapshot. Initialize every emitted byte, including reserved/padding bytes;
  never disclose host structure padding. Larger caller capacity does not add
  bytes to the logical native payload.
- **P04-C-07:** Native restore takes the exact logical payload length and rejects
  truncation, unexpected trailing data and oversized input. Read input only
  during the call; callers must keep it readable and unchanged and must provide
  valid, appropriately non-overlapping buffers. Define null/zero/alias cases
  explicitly. The C API does not promise to validate arbitrary invalid host
  pointers. Frontend fixed-size containers and padding are Phase 06 concerns,
  not permission for the native parser to ignore arbitrary trailing bytes.
- **P04-C-08:** Expose supported compatibility metadata and actionable mismatch
  information through the small native interface and restore diagnostics. Do
  not add a separate public preflight/validated-state object or inspection API
  in this phase without a concrete consumer need. Restore remains the single
  authoritative parser and revalidates every call. A future bounded envelope
  inspection convenience must reuse parsing checks and must not certify nested
  validity, authenticity or future restoration success.

#### Compatibility, encoding and initial exchange evidence

- **P04-C-09:** Use a small owned canonical binary encoding of fixed-width fields
  with explicit byte order, bounded component lengths and deterministic reserved
  bytes. No C/C++ struct dumps, pointers, host `size_t` layout or native-endian
  dependency records become the public format. Keep chip codecs private and
  identify their schema/ancestry. No compression, serializer dependency, general
  schema registry or automatic migration layer is needed. Researchers/planners
  choose exact field layouts and byte order, documenting why they fit the
  current pinned chip traversal.
- **P04-C-10:** Keep snapshot-format, replay-behavior, durable-save and public-ABI
  identities independent of package versions and one another. Snapshot import
  gates on supported format/chip-state ancestry, replay behavior, effective
  profile/configuration and media identity. Document/expose the other contracts
  separately; do not invent implemented save-format compatibility in Phase 04
  or require all four IDs in every payload. Changed guest semantics require
  replay-identity review even when the byte schema is unchanged; schema changes
  require format review even when guest behavior is unchanged.
- **P04-C-11:** Bind media identity to canonical role-labelled, length-delimited
  effective immutable media, in a stable role order after loader transforms,
  together with effective profile/configuration. Include optional-region
  presence, mapped extent and other interpretation-relevant properties. Do not
  bind to file paths, archive names, caller region order or a layout selector
  when different representations normalize to the same loaded bytes. Compute
  the identity on successful load and reuse it. Prefer SHA-256 using a small
  audited C primitive with provenance/notices and known-answer tests; no crypto
  framework is warranted. Existing test-only FNV digests are not the public
  foreign-media identity. A digest establishes neither authenticity nor rights,
  and does not replace parser or semantic validation.
- **P04-C-12:** Record exact source/dependency/toolchain/build identities as
  provenance, not an automatic source-SHA import gate when semantic identities
  remain compatible. Unknown/incompatible required schema or behavior fails
  closed; do not silently skip an unknown required component or promise older
  format migration. Compatibility metadata is an explicit maintained contract,
  not a claim that matching IDs prove correctness.
- **P04-C-13:** Prove same-build fresh-process continuation first, then one
  bidirectional named Debug/Release build-configuration pair on the available
  development host, reusing existing `owned-debug`/`owned-release` infrastructure
  where suitable. Compare real continuation on both ends, not only decoding.
  Record source/compiler/options/platform and profile/input identities. This
  does not qualify cross-compiler, cross-architecture or cross-OS exchange.
  Additional pairs can reuse existing CI lanes when their consumer value
  justifies the cost; no Cartesian exchange matrix or new runner fleet is
  required. Only passing named pairs enter the support matrix. Phase 07 must
  separately qualify the actual packages it ships.


</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| STATE-01 | A native integrator can restore a supported-boundary snapshot into a fresh loaded instance and obtain the same subsequent guest effects, video, PCM and deterministic timing as uninterrupted execution for identical future inputs. [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:35] | Complete state inventory and compare restored execution to an uninterrupted witness. |
| STATE-02 | A maintainer can reproduce supported continuation in a fresh process and across distinguishable independent instances, without relying on surviving host pointers, callbacks or hidden process state. [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:36] | Caller-owned bytes, fresh process and interleaved distinguishable-instance checks. |
| STATE-03 | A native integrator receives bounded, actionable rejection of malformed, truncated, oversized or semantically invalid snapshot data without changing the live machine's subsequent continuation or persistence ownership. [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:37] | Bounded exact parser, nested semantic validation, OOM injection, independent witness and retained-address checks. |
| STATE-04 | An integrator can identify snapshot-format, replay-behavior, durable-save and public-ABI compatibility separately, and incompatible media/profile/configuration or state identities are rejected before live-state mutation. [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:38] | Separate identity contracts and pre-mutation media/profile/state mismatch tests. |
| EVID-05 | A maintainer can run automated continuation, isolation and import-safety regressions whose negative controls detect meaningful omitted state and whose hostile-input coverage reaches nested chip payloads. [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:55] | Observation-sensitive omission controls plus nested chip input and allocation tests. |

</phase_requirements>

## Summary

Use a compact additive C state API over the opaque per-instance core. Encode fixed-width fields in a canonical big-endian byte stream; cache role-ordered normalized-media identity at successful load; validate compatibility, lengths and semantics before allocation; decode into private staging; then commit without fallible work while retaining destination backup-RAM address and host persistence ownership. [ASSUMED] API names and exact section layout remain design choices. Big-endian is recommended because current fixture parsing uses explicit big-endian helpers, not because a snapshot format exists. [VERIFIED: src/instance.c:1640-1647] The source defines gn_read32_be and gn_read16_be with these exact expressions: return ((uint32_t)bytes[0] << 24) | ((uint32_t)bytes[1] << 16) | ((uint32_t)bytes[2] << 8) | (uint32_t)bytes[3]; and return (uint16_t)(((uint16_t)bytes[0] << 8) | (uint16_t)bytes[1]);.

The CPU record is private test-only state, the Z80 adapter copies a private struct and checks only version/pins, and ymfm's reader zero-fills past the nested buffer. Treat these as implementation seams, not hostile-input parsers. [VERIFIED: experiments/owned_cpu/cpu.h:118-139; src/chips/z80_candidate.c:122-147; third_party/ymfm/src/ymfm.h:402-460]

MVS fixed mutable arrays total a source-derived **219,136 bytes** before CPU/chip state, metadata and staging. This is a lower bound, not a measured payload maximum. [VERIFIED: src/instance.c:2423-2434; src/sdk_private.h:302-327]

**Primary recommendation:** Use fixed bounded sections, exact nested consumption, explicit semantic checks and staged atomic commit; hash normalized role-labelled media once at load; prove behavior with fresh-process continuation, omission negative controls, nested hostile input and OOM tests. Measure total payload and peak staging memory during implementation before choosing caps.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Snapshot API and codec | API / Backend | — | State is owned by opaque instance and chip objects. [VERIFIED: src/instance.c:102-178] |
| Transfer-buffer allocation | Integrator / Host | API / Backend | Host owns contiguous bytes; core retains no buffer pointer. [VERIFIED: 04-CONTEXT.md:70-91] |
| Media identity gate | API / Backend | — | Loader owns normalized bytes and effective profile. [VERIFIED: src/instance.c:2350-2463] |
| Snapshot files/frontend containers | Host / Frontend | — | No filesystem I/O; frontend container work is Phase 06. [VERIFIED: 04-CONTEXT.md:70-91,367-378] |

## Project Constraints (from AGENTS.md)

- Owned runtime code is C17 by default; retain isolated C++14 ymfm behind private C, target-based CMake, CTest and pinned Unity. [VERIFIED: AGENTS.md:7]
- Keep the opaque per-instance core independent of frontend, filesystems, devices, network and wall clock; use explicit ownership, buffers, errors and deterministic guest time. [VERIFIED: AGENTS.md:8-9]
- Audit reused CPU/audio globals, callbacks, initialization races and every mutable field. [VERIFIED: AGENTS.md:9]
- Use explicit byte order and bounded resources; preserve source/license/update provenance for dependencies or copied code. [VERIFIED: AGENTS.md:10-12]
- Keep snapshot, replay, durable-save and public ABI identities separate. [VERIFIED: AGENTS.md:13]
- Use primary evidence and exact identities; preserve failed/unknown results and keep private media, snapshots and outputs out of Git/public CI. Hashes do not establish rights. [VERIFIED: AGENTS.md:17-21,38-42]

## Standard Stack

| Component | Version | Purpose | Recommendation |
|-----------|---------|---------|----------------|
| Owned C17 | Project default | Native API, canonical codec and stage/commit | Keep implementation in owned C. [VERIFIED: AGENTS.md:7-11] |
| CMake / CTest / Unity | CMake preset minimum 3.20; installed CMake 4.4.3 and CTest 4.4.3 | Build and tests | Extend current SDK targets; no new test framework. [VERIFIED: CMakePresets.json:1-12; CMakeLists.txt:850-909] |
| Vendored ymfm | Revision 81aec25ccbb98f4873a255f7551ac4dadac59b4a with local reset patch | YM2610 traversal | Reuse behind private C; add bounded exact-consumption wrapper, retain BSD notice. [VERIFIED: third_party/ymfm/NOTICE.md:1-3,24-33,47-57] |
| SHA-256 | No implementation/package selected | Normalized media identity | Select small audited C source, retain license/provenance, test known answers. [CITED: https://www.rfc-editor.org/rfc/rfc6234.html; https://csrc.nist.gov/Projects/Cryptographic-Algorithm-Validation-Program/Secure-Hashing] |

No new package install is recommended; package-legitimacy audit is not triggered.

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Owned fixed-section encoding | Generic serializer/schema registry | Adds compatibility/dependency surface without an in-scope need. |
| Cached SHA-256 | Test-only FNV or platform crypto library | FNV is explicitly excluded as public identity; platform crypto adds build/portability burden. [VERIFIED: 04-CONTEXT.md:118-128] |
| Staged no-fail commit | Mutate then roll back | Rollback can miss nested allocations, callbacks or host ownership. [VERIFIED: 04-CONTEXT.md:175-190] |
| Continuation output comparison | Round-trip bytes/state hash | Cannot detect behaviorally meaningful omissions. [VERIFIED: 04-CONTEXT.md:194-211] |

## Architecture Patterns

### System Architecture Diagram

~~~mermaid
flowchart LR
  Host[Host and matching loaded media] -->|caller bytes, exact length| Gate[Format profile replay media gate]
  Gate --> Parse[Bounded outer and nested validation]
  Parse --> Stage[Private staged machine state]
  Stage -->|all checks pass| Commit[Infallible commit]
  Commit --> Guest[CPU board video sound clocks continue]
  Guest -->|guest effects pixels PCM time| Host
  Gate -->|mismatch| Reject[Stable error; machine unchanged]
  Parse -->|invalid or OOM| Reject
~~~

### Complete State Inventory

| Subsystem | State to inventory | Required action | Evidence |
|-----------|--------------------|-----------------|----------|
| Immutable media/profile | Effective profile/config, role order, normalized bytes, optional region presence, mapped extent and interpretation | Hash post-transform bytes once after successful load; exclude ROM bytes from state payload | [VERIFIED: src/instance.c:2350-2463] |
| Main CPU | Registers, PC/previous PC, stack banks, SR/IR, STOP, IRQ/reset pending, fault state and counters | Encode named fixed-width values; rebuild bus/allocator callbacks | [VERIFIED: experiments/owned_cpu/cpu.h:118-167] |
| Board memory | Work, backup, palette and video RAM | Fixed sizes; stage copies then apply into existing destination allocations to preserve backup-RAM address | [VERIFIED: src/instance.c:2423-2443] |
| Board timing/video/watchdog | Frame cycle/carry/count, pending IRQ, video offset/modulo/read buffer, animation, watchdog remaining/generation/counters | Encode future-affecting values; validate ranges and relations | Frame runner repays carry and stores modulo frame budget. [VERIFIED: src/instance.c:3029-3060] |
| Calendar | Time/shift registers, pins/command, tick remainder, timer enable/deadline/period state | Fixed scalar fields and relationship checks | [VERIFIED: src/sdk_private.h:268-296] |
| Sound board and Z80 | Sound RAM/banks/latches, IRQ/NMI, main-clock remainder, decoder microstate, pins/cycles | Serialize future state; rebind media/callbacks; validate actual decoder states, not only max integer | Current restore checks only version and pin mask. [VERIFIED: src/sdk_private.h:302-327; src/chips/z80_candidate.c:122-147] |
| YM2610/wrapper | YM traversal plus wrapper now/busy/deadlines/enables, clock remainder and required failure state | Exact bounded nested codec; sticky underflow and exact consumption | YM traversal covers address/status/FM/SSG/resampler/ADPCM; wrapper state is outside traversal. [VERIFIED: third_party/ymfm/src/ymfm_opn.cpp:1892-1903; src/chips/ym2610_candidate.cpp:212-246] |
| PCM converter | Left/right history, cursor, output phase | Serialize histories and phase/cursor | [VERIFIED: src/sdk_private.h:302-327] |
| Protocol diagnostics | Event ring, sequences, poll state and counters | Preserve anything affecting later observations; document resets of trace-only fields | [VERIFIED: src/sdk_private.h:462-491] |
| Host transient | Allocator, callback addresses, active audio/video buffers, active PCM sink/call counters | Exclude and rebuild/rebind | Frame path clears sink state before return. [VERIFIED: src/instance.c:3826-3840] |

The 219,136-byte array subtotal is work 65,536 + backup 65,536 + palette 16,384 + video 0x8800 × 2 = 69,632 + sound RAM 0x800 = 2,048. It excludes CPU/chips, metadata and staging; measure exact payload and peak staging in implementation before setting caps. [VERIFIED: src/instance.c:2423-2434; src/sdk_private.h:302-327]

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Generic serialization/migration | Framework, compression or schema registry | Small owned fixed-section codec | Current contract is bounded and has no migration need. |
| Nested chip implementations | Duplicate/public chip codecs | Private adapters over pinned CPU/Z80/YM sources with validation | Retains provenance; existing seams are not hostile-safe. [VERIFIED: experiments/owned_cpu/cpu.h:118-120; src/chips/z80_candidate.c:122-147; third_party/ymfm/NOTICE.md:47-57] |
| Media hash | Test-only FNV or unaudited crypto | Small audited SHA-256 C code and KAT | Required algorithm, but source choice remains to be pinned. [CITED: https://www.rfc-editor.org/rfc/rfc6234.html] |
| Persistence I/O | File access in core state API | Host persistence around caller-owned bytes | Keeps filesystem/durability out of machine state. [VERIFIED: 04-CONTEXT.md:70-91] |

## Common Pitfalls

- **Omitted timing/audio state:** Frame carry, CPU overshoot, pending IRQ, Z80 microstate, YM deadlines/remainders and PCM histories cause future divergence. Seed nonzero phases and compare future observations. [VERIFIED: src/instance.c:3029-3060; src/sdk_private.h:317-327; src/chips/ym2610_candidate.cpp:212-246]
- **Status-only capture gate:** Raw CPU returns GN_RUN_FAULT while mapped status is GN_STATUS_OK; inspect explicit fault latches. [VERIFIED: src/instance.c:2577-2584]
- **Raw struct as wire format:** CPU test record is expressly not a wire format; Z80 restore checks only version/pins. Encode named fields and validate relations. [VERIFIED: experiments/owned_cpu/cpu.h:118-120; src/chips/z80_candidate.c:122-147]
- **ymfm underflow accepted:** Reader returns zero beyond buffer; add sticky underflow and exact nested consumption. [VERIFIED: third_party/ymfm/src/ymfm.h:442-460]
- **Whole-image replacement:** Frees old image/save RAM; preserve backing address and rebind callbacks. [VERIFIED: src/instance.c:2423-2434,2506-2509]
- **Uncovered allocations:** Z80 C calloc and YM C++ new/vector lie outside outer allocator injection. Inject nested failures and verify cleanup. [VERIFIED: src/chips/z80_candidate.c:68-78; third_party/ymfm/src/ymfm.h:402-414]
- **Round-trip mistaken for behavior:** Negative controls must fail on an intended guest/video/PCM/time assertion. [VERIFIED: 04-CONTEXT.md:194-211]

## Code Examples

For every byte reader: reject if cursor exceeds input length or requested count exceeds remaining bytes; advance only after bounds check; require cursor equals section length at nested completion. Proposed invariant, not current snapshot implementation. [ASSUMED]

## State of the Art

| Old Approach | Current Approach | Impact |
|--------------|------------------|--------|
| Raw struct bytes/pointers | Canonical fixed-width fields, explicit byte order, exact lengths | Avoid host layout coupling; semantic validation remains needed. [VERIFIED: 04-CONTEXT.md:102-109] |
| Serialized size grows after content load | Libretro guide says size cannot increase during loaded-content lifetime | Content-bound max is compatible groundwork, not current frontend support. [CITED: https://docs.libretro.com/development/cores/developing-cores/] |
| STOP treated as terminal fault | Preserve normal STOP continuation state | NXP manual covers STOP semantics; no board-timing claim is inferred. [CITED: https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf] |


## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Big-endian is the preferred canonical scalar order, using current guest-read precedent. | Summary | This is a new format choice, not existing contract; decide before implementation. |
| A2 | A small owned SHA-256 C implementation can meet source/license/maintenance needs. | Standard Stack | If its source closure is not acceptably small, revisit through GSD; retain SHA-256 requirement. |
| A3 | Staged CPU/chip objects or private apply seams can make commit infallible while rebinding callbacks. | Patterns | If not proven, reject same-faulted-target recovery while retaining fresh-instance restore. |
| A4 | 219,136 bytes is only a lower bound; total payload/staging cap is not measured. | Summary | Wrong cap risks memory exhaustion or truncation. |
| A5 | A full-SDK Release lane must be added or explicitly configured; current presets lack sdk-release. | Validation | CPU-only owned presets may not exercise full SDK exchange. [VERIFIED: CMakePresets.json:4-11] |

## Open Questions — RESOLVED planning dispositions

**Resolution recorded 2026-10-25 during plan revision.** All five questions have explicit design answers and binding execution gates below. RESOLVED means the planning route and admission criteria are settled; it does not report an implemented codec, proven commit feasibility, measured sizes or passing exchange. The original concerns and source observations are retained here. No runtime campaign ran to produce these dispositions.

### Q1 — RESOLVED: pinned Z80 admissibility derives from decoder transitions

**Original concern:** Which Z80 decoder control states and field relations are valid at returned call boundaries? Current restore checks only snapshot version and pin mask. [VERIFIED: src/chips/z80_candidate.c:122-147]

**Design answer:** Treat the pinned `third_party/chips/z80.h` generated switch cases and their control-field assignments as the authority for an explicit admissible set, including interrupt/NMI/HALT and non-idle microinstruction states. Validate holes and step/index/prefix/im/opcode/pin/internal-latch relations before applying staged state; a maximum step number is insufficient. This is a source-derived validation design, not a fabricated completed table. Every encoded decoder field must have a domain/relationship entry with a source reference in `docs/state-z80-inventory.md` before the codec is admitted.

**Creating tasks and acceptance:** 04-02-01 derives the sets/relations and implements the codec/validator; 04-02-02 records the inventory and source ancestry. `z80_admission_contract` must execute legal non-idle continuation and invalid-hole/relationship cases with identical future bus effects/IRQ/cycles against an independently bound witness. 04-06-01 must reach the actual nested validator with coherent-envelope hostile cases and detect disabled-validation controls. Missing admissibility coverage blocks chip and machine-state admission.

**Reopen if:** a returned-call microstate cannot be represented and safely validated, or passing legal-state/invalid-relation evidence cannot be produced. Preserve P04-C-01/P04-C-16; do not force chips idle or weaken validation.

### Q2 — RESOLVED: staged guest graph, retained destination storage, no-fail commit

**Original concern:** Can a staged CPU/chip graph be transferred and rebound with no fallible commit while preserving destination backup-RAM address? Current CPU restore rejects faulted targets. [VERIFIED: experiments/owned_cpu/cpu.c:10249-10287]

**Design answer:** Promote a private production CPU capture/validate/apply seam in 04-01-01. Decode complete CPU/board/chip state and reconstruct caches in a privately allocated staging graph whose callbacks address staging only. After all semantic checks and fallible work finish, commit named guest fields/handles with no-fail rebinding and copy historical guest backup RAM into the existing destination allocation. Keep destination media, allocator and host ownership outside the restored graph; do not use the media loader's whole-image swap/free. A fully replaceable faulted guest graph may recover only at successful commit; a fault class that cannot be wholly replaced must reject explicitly with its prior fault/continuation/ownership unchanged, per P04-C-03. Fresh-instance complete restoration remains required.

**Creating tasks and acceptance:** 04-02/03 supply private chip staging/rebind seams; 04-04-01 integrates the transaction and 04-04-02 tests lifecycle/fault classes. 04-06-02 injects every actual outer/CPU/Z80/C++ new/vector allocation failure and checks partial cleanup. `state-machine` and `sdk_state_oom` must prove unchanged retained backup-RAM address/host-owner sentinels, independent future observations after rejection, and no allocation, callback or guest execution once commit starts. This is the binding feasibility gate; implementation feasibility remains unproven until those tests run.

**Reopen if:** complete fresh-instance state cannot be safely committed, destination address stability fails, or commit retains any fallible work. Explicit faulted-target rejection is permitted only for the narrow class allowed by P04-C-03, never as a waiver of whole-machine fresh-instance continuation or atomic rejection.

### Q3 — RESOLVED: schema-derived bounds with mandatory measured admission

**Original concern:** What are exact encoded sizes and peak staging memory? The source-derived 219,136-byte mutable-array subtotal excludes CPU/chips, metadata and staging; private payloads/captures must stay outside tracked files/public logs.

**Design answer:** Use fixed profile-specific required sections and trusted schema sizes, with exact checked total-length arithmetic and a side-effect-free loaded-content maximum cached through reset/restore. Allocate staging from those trusted requirements, never imported counts. Calculate each maximum from the implemented field layout and bounded private chip traversal; validate that calculation against measured successful captures and C/C++ staging high-water/lifetime accounting. Exact byte totals, peak memory, import work and feedback latency are explicitly unmeasured now. They are execution outputs required before admission, not unanswered API or ownership choices; no numeric cap is invented here.

**Creating tasks and acceptance:** 04-04-02 records exact per-profile capacity/payload and schema calculation; 04-06-02 measures actual staging/high-water/import bounds under successful and injected-failure paths; 04-08-02 closes measurements for the selected local MVS profile without publishing private material. Capacity-minus-one/exact/plus-one, exact/truncated/extended/oversized input and checked-overflow cases must pass, maxima must stay stable through reset/restore, and every measured payload/allocation/work path must fit the documented trusted bound. Unmeasured required limits or exceeded bounds block acceptance; preserve failures.

**Reopen if:** a measured state-size or real consumer requirement overturns contiguous buffers, a bound cannot cover legitimate states, or observed staging/work cannot be kept within the selected resource contract. Follow P04-C-06/P04-C-15/P04-C-20 rather than substituting arbitrary lifetime limits.

### Q4 — RESOLVED: conservative continuation membership plus complete counter audit

**Original concern:** Which protocol/diagnostic counters affect later observations? Public observation consumers and overflow behavior can make diagnostic-looking fields future-affecting. [VERIFIED: src/sdk_private.h:462-491]

**Design answer:** Default all mutable CPU/board/protocol/sound/calendar/converter counters to canonical continuation whenever their value, overflow, saturation, indexing or reported future result can matter. Exclude a counter/history only after tracing every read to show it is observation-only; record the reset and public observation semantics explicitly. Host binding/ownership and caller output queues remain excluded regardless of counter naming. The field-by-field source audit is a codec-admission prerequisite, not permission to guess which fields are dispensable.

**Creating tasks and acceptance:** 04-01-03 creates `docs/state-inventory.md`; 04-02/03 finish chip inventories; 04-04-01/02 implement and reconcile every field with its consumers, encoding or reconstruction/reset policy. 04-05-01 requires seeded meaningful future guest/video/PCM/time observations and intended-assertion omission controls for each state family. No unclassified field may remain at codec admission; a counter exclusion requires documented source evidence and its explicit observation-reset contract. The final membership audit is not represented as already completed research.

**Reopen if:** a supposedly observation-only field changes future execution, resource-limit behavior or promised observations, or exclusion conflicts with P04-C-04/P04-C-19. Reclassify and add the corresponding regression; do not relax the continuation comparison.

### Q5 — RESOLVED: add full-SDK Release and exchange distinct runner processes

**Original concern:** Which full-SDK Debug/Release route supports bidirectional exchange? Existing presets have sdk-debug and sanitizer lanes plus CPU-experiment owned-debug/owned-release; sdk-release does not yet exist. [VERIFIED: CMakePresets.json:4-11]

**Design answer:** 04-07-02 creates sdk-release configure/build/test presets inheriting full sdk-debug options, selecting Release with a separate build directory and the existing bounded jobs/no-tests-error conventions. Keep owned-* as CPU-experiment routes. First pass same-build fresh-process continuation using the 04-07-01 host runner, then export Debug/import Release and export Release/import Debug using distinct prepared executables and new OS processes. Compare real future guest effects/raw pixels/exact PCM/time for the same inputs. Source/compiler/options/platform/media identities are provenance; semantic IDs remain the import gate.

**Creating tasks and acceptance:** 04-07-01 creates `sdk_state_process` and `tests/sdk/test_state_exchange.py`; `sdk_state_process` must prove the exporter terminated before import. 04-07-02 prepares both full SDK builds and runs the exact bidirectional exchange command in its verification block. Both directions require nonzero observations and distinct executable/configuration identities. Only actual passing named pairs enter `docs/native-state.md`; absent binaries, same-binary substitution, decode-only success or unavailable toolchain results do not qualify. Pair support remains unproven until execution.

**Reopen if:** the named full-SDK pair cannot reproduce continuation despite compatible semantic identities. Preserve the failed pair and repair or route the narrow blocker; no broader compiler/architecture/OS or Phase07 package support follows from this design.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|-------------|-----------|---------|----------|
| CMake | Build | ✓ | 4.4.3 observed; preset minimum 3.20 | — |
| Ninja | Presets | ✓ | 1.13.2 observed | Alternate CMake generator is a distinct tested identity. |
| CTest | Regression suite | ✓ | 4.4.3 observed | — |
| Apple Clang | C/C++ compilation | ✓ | 21.0.1 observed | Other toolchains need separately named evidence. |
| Python 3 | Existing mutation/minimizer tooling | ✓ | 3.14.4 observed | No Python runtime dependency is introduced. |
| ymfm | YM state seam | ✓ | Pinned vendored source revision and local reset patch | No fallback selected. |

These are host observations dated 2026-10-25, not support-minimum claims. Existing SDK Debug tree was configured and ctest -N enumerated tests only; no tests or runtime campaigns ran in this research pass. No new package, service or database is required. [VERIFIED: local tool probes and ctest -N; CMakePresets.json:1-11; third_party/ymfm/NOTICE.md:1-3]

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | CTest plus existing Unity dependency [VERIFIED: CMakeLists.txt:850-878] |
| Config file | CMakeLists.txt and CMakePresets.json |
| Quick command | Proposed state API/unit and mutation targets, then targeted CTest labels |
| Full suite | ctest --preset sdk-debug --output-on-failure |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Evidence | Existing? |
|--------|----------|-----------|--------------------|-----------|
| STATE-01 | Uninterrupted vs restored future guest effects, raw pixels, exact PCM and clocks; seed frame carry, overshoot, STOP/IRQ, calendar/watchdog, YM and filter phases. | integration | New SDK fixture continuation test; assertions compare outputs and time, not bytes only. | No whole-machine state tests. |
| STATE-02 | Exchange in fresh child process; interleave distinguishable A/B instances and repeated restores. | integration | New process helper/test using public fixture and caller-owned snapshot bytes. | Existing process/isolation patterns only. [VERIFIED: CMakeLists.txt:900-909] |
| STATE-03 | Truncated/oversized/trailing/nested-invalid/mismatch/OOM rejected with target unchanged. | unit + integration | New deterministic state mutation corpus; after every rejection compare future continuation to independent witness and assert retained address/ownership. | Existing media/call mutation infrastructure, not state parsing. [VERIFIED: CMakeLists.txt:888-894; tests/fuzz/sdk_mutation.c:25-33] |
| STATE-04 | Separate format/replay/save/ABI identities; wrong media/profile/config/schema rejected before mutation. | unit + integration | Header/identity tests plus named actual Debug↔Release continuation in both directions. | No state identities exist yet. |
| EVID-05 | Deliberately omit meaningful state and require corresponding observable assertion to fail; nested Z80/YM malformed data and C/C++ OOM tested. | integration + hostile-input | New omission controls and bounded minimized regressions in CTest. | Existing controls/mutation patterns only. [VERIFIED: CMakeLists.txt:888-909] |

### Sampling Rate and Wave 0 Gaps

- Per task: affected codec/API test plus relevant existing SDK contract tests.
- Per wave: full sdk-debug CTest; run relevant import cases under sdk-asan-ubsan and independent-instance concurrency under sdk-tsan.
- Phase gate: fresh-process same-build continuation and one named full-SDK Debug/Release pair exchanging and continuing in both directions; record source/compiler/options/platform/media/input identities.
- Wave 0: implement public size/capture/restore API, canonical codec, cached media SHA-256 and KAT; private CPU/Z80/YM validation/staging seams; nested C/C++ failure injection; continuation witness, negative controls, process test, and a full-SDK Release route. Existing preset list has no sdk-release. [VERIFIED: CMakePresets.json:4-11]

## Security Domain

Security enforcement is enabled in project config. The parser consumes untrusted bytes. ASVS 5.0.0 is a web-application standard, so use categories as a proportional checklist rather than a claim of project-wide compliance. [CITED: https://asvs.owasp.org/; https://devguide.owasp.org/en/08-culture-process/04-asvs/]

| ASVS Category | Applies | Control |
|---------------|---------|---------|
| V2 Authentication | No | No authentication boundary. |
| V3 Session Management | No | No web session. |
| V4 Access Control | No | No authorization mechanism; host owns instance access. |
| V5 Validation, Sanitization and Encoding | Yes | Checked length arithmetic, exact consumption, bounded allocations/work, semantic field and relation validation. [CITED: https://devguide.owasp.org/en/08-culture-process/04-asvs/] |
| V6 Stored Cryptography | Limited | SHA-256 is media identity only, not encryption/authentication/signature or rights proof; test implementation against published known-answer vectors. [CITED: https://www.rfc-editor.org/rfc/rfc6234.html; https://csrc.nist.gov/Projects/Cryptographic-Algorithm-Validation-Program/Secure-Hashing] |

| Threat | STRIDE | Mitigation |
|--------|--------|------------|
| Length overflow, truncation, invalid decoder state | Tampering / Elevation | Remaining-length checks, exact nested readers, semantic validator before commit; malformed-input tests. |
| Attacker-controlled counts or long loops | Denial of service | Fixed schema sizes, input cap and bounded per-call work; allocate only from trusted expected sizes. |
| Partial mutation or callback leakage | Tampering / DoS | Private staging, staging-only callbacks, no-fail commit, witness after rejection. |
| Foreign media/profile accepted | Spoofing / Tampering | Role-ordered normalized-media identity and explicit profile/config/replay identity gate. |
| C++ exception crosses C boundary | DoS | Catch all exceptions, clean staging and report stable C failure. [VERIFIED: third_party/ymfm/NOTICE.md:47-57] |
| Error leaks paths/bytes/pointers | Information disclosure | Bounded static categories, section/field/offset only; never echo input strings. [VERIFIED: 04-CONTEXT.md:148-158] |

## Sources

### Primary local sources

- AGENTS.md:7-42 — project engineering, evidence and privacy constraints.
- REQUIREMENTS.md:35-38,55,64-105 and ROADMAP.md:27-36 — phase requirements/acceptance.
- 04-CONTEXT.md:35-229 — locked decisions; proposals, not implementation evidence.
- src/instance.c:102-178,2350-2509,2551-2605,3029-3060,3735-3860 — image state, media normalization, status mapping, timing carry and frame-buffer lifecycle.
- src/sdk_private.h:268-355,462-491 — calendar/sound/PCM/protocol fields.
- experiments/owned_cpu/cpu.h:118-170 and cpu.c:10106-10288 — private CPU state and restore validation.
- src/chips/z80_candidate.c:122-147; third_party/chips/NOTICE.md — private Z80 seam and source ancestry.
- src/chips/ym2610_candidate.cpp:24-80,212-246,412-453,528-570; third_party/ymfm/src/ymfm.h:400-460; ymfm_opn.cpp:1892-1903; NOTICE.md:1-57 — wrapper, nested traversal, reader and license ancestry.
- CMakePresets.json:1-31; CMakeLists.txt:850-909; tests/fuzz/sdk_mutation.c:25-33 — current build/test tools and bounded mutation patterns.
- src/libretro/libretro_core.c:721-745 — adapter serialization remains stubbed; actual frontend support is deferred.

### External primary documentation (cited; not Glueyneo qualification)

- [Libretro core development overview](https://docs.libretro.com/development/cores/developing-cores/) — serialization size across content lifetime; checked 2026-10-25.
- [NXP M68000 Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) — STOP semantics; not Neo Geo board timing evidence.
- [Pinned Z80 decoder source](https://github.com/floooh/chips/blob/9e88298ce56319953ac7a43213a1120359f7a3a6/chips/z80.h) — upstream ancestry; local vendored file remains source of truth.
- [RFC 6234](https://www.rfc-editor.org/rfc/rfc6234.html) and [NIST Secure Hashing CAVP vectors](https://csrc.nist.gov/Projects/Cryptographic-Algorithm-Validation-Program/Secure-Hashing) — SHA-256 reference and informal KAT vectors.
- [LLVM libFuzzer documentation](https://www.llvm.org/docs/LibFuzzer.html) — narrow deterministic target guidance; no fuzzer dependency recommended.
- [OWASP ASVS 5.0.0](https://asvs.owasp.org/) — current version/category checklist; web-app scope limits transfer.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — existing C17/build/test and pinned chip sources are read directly; no package addition.
- Architecture: HIGH on ownership/boundary rules; MEDIUM on no-fail chip commit until implemented.
- Pitfalls: HIGH on source-level reader/callback behavior; MEDIUM on exact state classification until observation tests.

**Research date:** 2026-10-25
**Valid until:** 2026-11-24 for local stable guidance; recheck external docs before changing dependencies.


