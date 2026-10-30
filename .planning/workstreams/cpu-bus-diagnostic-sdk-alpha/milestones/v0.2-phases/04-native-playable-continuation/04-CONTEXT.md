# Phase 04: Native playable continuation - Context

**Gathered:** 2026-10-25
**Status:** Discussion decisions locked; planning completed for 04-01 through 04-08; no implementation or runtime qualification completed

<domain>
## Phase Boundary

Safely restore the existing bounded diagnostic/public-fixture and selected MVS
machine into independently loaded instances and fresh processes, reproducing
future guest effects, raw video, exact core PCM and deterministic time for the
same future inputs. Phase 04 owns STATE-01–04 and EVID-05 in the approved v0.2
requirements. Those requirements and their acceptance interpretation remain
unchanged; this discussion selects the native contract within them.

Full snapshots restore historical guest backup RAM. Host persistence ownership,
ACK lineage, outstanding host I/O and device queues never rewind with guest
state. Durable-save implementation belongs to Phase 05; actual RetroArch
serialization/SAVE_RAM policies to Phase 06; delivery, examples and AUD-02/03
repairs to Phase 07. Preserve the interfaces those phases need without claiming
their acceptance here. No new game, BIOS, board, memory-card or hardware-fidelity
scope is added.
</domain>


**Planning parser compatibility (2026-10-25):** OpenGSD 1.18.0 rejected the
original `P04-C-*` decision grammar in its blocking coverage gate. Each `D4-NN`
is a parser-compatible alias of the same-numbered `P04-C-NN`; original IDs,
wording, authority and scope are preserved. This changes identifiers only,
not the approved decisions.

<decisions>
## Implementation Decisions

The user selected all four discussion areas, requested independent breadth/depth
and primary-source research with an adversarial synthesis, and directed us to
automatically follow the coherent recommendations. The decisions below are that
synthesis, not a claim of implemented behavior. Three read-only specialist
reviews covered capture/state, API/compatibility and hostile import; the
security reviewer also challenged the combined policy.

### Capture boundaries and complete machine state

- **D4-01:** (**P04-C-01**) Support capture between non-overlapping calls on a healthy loaded
  instance after successful load/reset and ordinary raw-budget or frame
  execution returns. Include normal main-CPU STOP. Preserve main-instruction
  overshoot, frame carry, secondary-chip microstate and pending events exactly;
  do not require every chip to be idle or advance anything to find a convenient
  boundary. Read-only queries and rejected calls that leave the machine
  unchanged do not invalidate an otherwise eligible boundary.
- **D4-02:** (**P04-C-02**) Reject capture from guest-faulted or runtime/device-fault-latched
  machines, unloaded instances, active execution and callbacks. Do not infer
  eligibility solely from `gn_status`: the raw path can report `GN_RUN_FAULT`
  with `GN_STATUS_OK`. Never reset, tick chips, poll host input or emit output
  to make capture succeed. Keep the existing one-caller-per-instance contract;
  this adds no lock-based reentrancy or mid-call capture feature.
- **D4-03:** (**P04-C-03**) Restore a validated known-good snapshot into a matching loaded
  instance, including a fresh instance and, where the full commit safely
  replaces faulted guest state, the same faulted instance. Clear superseded
  guest fault latches only during successful commit. If recovery cannot safely
  replace all affected state, reject explicitly without executing or repairing
  the target as a side effect; retain its prior fault state on rejection.
- **D4-04:** (**P04-C-04**) Inventory every owned and imported field by its effect on future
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

### Native integrator workflow and buffer ownership

- **D4-05:** (**P04-C-05**) Use caller-owned contiguous byte buffers for capture and restore.
  The core retains no transfer-buffer pointer after return and performs no file,
  stream, device or network I/O. Keep size query, capture and restore a compact
  additive C interface. No library-owned blob/release pair, stream callback API,
  public allocator callback or generic serialization framework is justified.
- **D4-06:** (**P04-C-06**) Expose a side-effect-free content-bound maximum available after
  successful load, stable through reset/restore until content replacement or
  unload, and report the exact payload length on successful capture. Prefer
  fixed component sizes and deterministic offsets where practical. A host can
  allocate/reuse one buffer at the maximum. Capture rejects insufficient
  capacity before writing a partial payload or changing the machine. Specify
  all output/count behavior on other errors; no failed call returns a usable
  snapshot. Initialize every emitted byte, including reserved/padding bytes;
  never disclose host structure padding. Larger caller capacity does not add
  bytes to the logical native payload.
- **D4-07:** (**P04-C-07**) Native restore takes the exact logical payload length and rejects
  truncation, unexpected trailing data and oversized input. Read input only
  during the call; callers must keep it readable and unchanged and must provide
  valid, appropriately non-overlapping buffers. Define null/zero/alias cases
  explicitly. The C API does not promise to validate arbitrary invalid host
  pointers. Frontend fixed-size containers and padding are Phase 06 concerns,
  not permission for the native parser to ignore arbitrary trailing bytes.
- **D4-08:** (**P04-C-08**) Expose supported compatibility metadata and actionable mismatch
  information through the small native interface and restore diagnostics. Do
  not add a separate public preflight/validated-state object or inspection API
  in this phase without a concrete consumer need. Restore remains the single
  authoritative parser and revalidates every call. A future bounded envelope
  inspection convenience must reuse parsing checks and must not certify nested
  validity, authenticity or future restoration success.

### Compatibility, encoding and initial exchange evidence

- **D4-09:** (**P04-C-09**) Use a small owned canonical binary encoding of fixed-width fields
  with explicit byte order, bounded component lengths and deterministic reserved
  bytes. No C/C++ struct dumps, pointers, host `size_t` layout or native-endian
  dependency records become the public format. Keep chip codecs private and
  identify their schema/ancestry. No compression, serializer dependency, general
  schema registry or automatic migration layer is needed. Researchers/planners
  choose exact field layouts and byte order, documenting why they fit the
  current pinned chip traversal.
- **D4-10:** (**P04-C-10**) Keep snapshot-format, replay-behavior, durable-save and public-ABI
  identities independent of package versions and one another. Snapshot import
  gates on supported format/chip-state ancestry, replay behavior, effective
  profile/configuration and media identity. Document/expose the other contracts
  separately; do not invent implemented save-format compatibility in Phase 04
  or require all four IDs in every payload. Changed guest semantics require
  replay-identity review even when the byte schema is unchanged; schema changes
  require format review even when guest behavior is unchanged.
- **D4-11:** (**P04-C-11**) Bind media identity to canonical role-labelled, length-delimited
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
- **D4-12:** (**P04-C-12**) Record exact source/dependency/toolchain/build identities as
  provenance, not an automatic source-SHA import gate when semantic identities
  remain compatible. Unknown/incompatible required schema or behavior fails
  closed; do not silently skip an unknown required component or promise older
  format migration. Compatibility metadata is an explicit maintained contract,
  not a claim that matching IDs prove correctness.
- **D4-13:** (**P04-C-13**) Prove same-build fresh-process continuation first, then one
  bidirectional named Debug/Release build-configuration pair on the available
  development host, reusing existing `owned-debug`/`owned-release` infrastructure
  where suitable. Compare real continuation on both ends, not only decoding.
  Record source/compiler/options/platform and profile/input identities. This
  does not qualify cross-compiler, cross-architecture or cross-OS exchange.
  Additional pairs can reuse existing CI lanes when their consumer value
  justifies the cost; no Cartesian exchange matrix or new runner fleet is
  required. Only passing named pairs enter the support matrix. Phase 07 must
  separately qualify the actual packages it ships.

### Rejection diagnostics, nested safety and atomic commit

- **D4-14:** (**P04-C-14**) Return stable machine-readable reason categories, with a bounded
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
- **D4-15:** (**P04-C-15**) Validate the outer structure with overflow-safe remaining-length
  checks and fixed profile/schema limits before allocating or entering nested
  codecs. Then validate exact nested lengths/consumption, enums, booleans,
  selectors, decoder states, ranges and cross-field relations before commit.
  Reject duplicate/missing/unknown required components and noncanonical reserved
  values. Allocate from trusted bounded requirements, not arbitrary imported
  counts. Bound input size, staging memory and work per import; choose measured
  limits during research rather than arbitrary lifetime run counts.
- **D4-16:** (**P04-C-16**) The private Z80 struct restore and ymfm traversal are reusable
  seams, not qualified hostile-input parsers. Validate Z80 control state against
  the pinned decoder's admissible states and relations, not merely a maximum
  integer. Reject invalid YM enums/ranges and truncated/extended nested payloads;
  require a reader that reports exhaustion and exact consumption rather than
  relying on ymfm's zero-on-exhaustion behavior. Include wrapper timer/busy/
  clock state as well as chip state. Keep any dependency changes narrow, pinned,
  licensed and documented; a C rewrite is not a milestone prerequisite.
- **D4-17:** (**P04-C-17**) Stage all decoded guest state, reconstruction and fallible
  allocations privately; only commit after complete validation. Staging may use
  private callbacks bound solely to staging state, never live bindings or host
  output callbacks. Design commit to have no fallible work or guest execution.
  Preserve destination host ownership and required memory lifetimes; keep the
  backup-RAM backing address stable on successful state restores as groundwork
  for Phase 06. Do not reuse whole-image swap/free blindly. On rejection,
  subsequent guest output/time/state, host ownership and all retained addresses
  remain unchanged. Phase 05 supplies actual ACK semantics and tests; this
  separation does not qualify them early.
- **D4-18:** (**P04-C-18**) Cover staging allocation failures including nested chip C
  allocation and C++ `new`/vector paths, not only the current outer test
  allocator. Exercise partial construction/cleanup and faulted-target recovery.
  Keep the public allocation surface unchanged unless a real integrator need
  appears. Never implement live mutation followed by best-effort rollback as
  the public rejection guarantee.

### Evidence and limits carried into planning

- **D4-19:** (**P04-C-19**) Plan the earliest useful automated checks for all five owned
  requirements: unchanged-machine capture, exact uninterrupted-versus-restored
  guest/video/PCM/time comparisons, distinguishable interleaved/concurrent
  instances, actual new processes, repeated restore and negative controls that
  deliberately omit meaningful state. Include raw overshoot/frame carry,
  STOP/pending interrupts, banked sound, calendar/watchdog and nonzero timer/
  filter phases. A control passes only when the intended observation assertion
  detects its fault; round-trip bytes, silence, crashes or timeouts are not
  sufficient continuation evidence.
- **D4-20:** (**P04-C-20**) Reuse existing bounded mutation/minimization and CTest/local-CI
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
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read the current scope and applicable implementation
references before planning or implementing.** Historical receipts establish
only their named old identities; this context does not refresh them.

### Current scope, policy and dated direction

- `AGENTS.md` — engineering, privacy and workflow boundaries.
- `.planning/PROJECT.md` — shared product/language/host constraints; the newer
  active v0.2 workstream documents below own this milestone's scope and route.
- `.planning/METHODOLOGY.md` — role analysis, adversarial synthesis, proportionate
  evidence, ordinary development iteration and pauses between GSD steps.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` — active position.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md` — approved
  requirements, acceptance interpretation and exclusions, especially STATE-01–04
  and EVID-05.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md` — Phase 04
  success criteria and unique requirement ownership across Phases 04–07.
- `.planning/preparation/README.md` and `.planning/preparation/DECISIONS.md` —
  dated provenance/retrieval policy, not current implementation claims.
- `.planning/preparation/2026-10-25-continuation-persistence-direction.md` —
  primary-source direction, alternatives, evidence gaps and reopening triggers.
- `.planning/preparation/2026-10-25-continuation-frontend-research.md` — pinned
  frontend retention, size and SRAM-policy constraints for downstream design.

### Native runtime, chips and evidence patterns

- `include/glueyneo/glueyneo.h` — current additive native API, ownership,
  execution results, video/PCM buffers and non-reentrancy.
- `src/instance.c` and `src/sdk_private.h` — loaded image/state ownership,
  transactional media loading, raw/frame timing, failure state and PCM history.
- `experiments/owned_cpu/cpu.h` — private CPU state/callback seam; not a public
  wire format.
- `src/chips/z80_candidate.c`, `src/chips/z80_candidate.h` and
  `third_party/chips/z80.h` — actual decoder and private restore checks.
- `src/chips/ym2610_candidate.cpp`, `src/chips/ym2610_candidate.h`,
  `third_party/ymfm/src/ymfm.h` and `third_party/ymfm/NOTICE.md` — wrapper state,
  nested traversal behavior, pinned ancestry and local patch/license duties.
- `src/libretro/libretro_core.c`, `third_party/libretro/libretro.h` and
  `third_party/libretro/NOTICE.md` — future adapter constraints; current stubbed
  serialization/memory exposure is not implemented state/persistence support.
- `tests/sdk/test_sdk.c`, `tests/sdk/test_support.h`,
  `tests/owned_cpu/test_state.c`, `tests/fuzz/sdk_mutation.c`,
  `tests/fuzz/minimize.py` and `tests/fuzz/regressions.json` — reusable ownership,
  failure-injection, continuation and bounded mutation patterns.
- `tests/fixture/rights-manifest.json`, `tests/fixture/public_sound_guest.c` and
  `tests/fixture/ORACLE.md` — public fixture source/rights and oracle limits.
- `CMakePresets.json`, `docs/audio-contract.md`, `docs/ownership-and-errors.md`,
  `docs/testing.md` and `tests/consumers/test_playable_install.py` — exercised
  build/consumer conventions, boundary contracts and exact-prose interfaces.

### External primary sources inspected for this discussion

Accessed 2026-10-25; evolving web guidance is dated research, not a dependency
pin or Glueyneo qualification.

- [NXP M68000 Programmer's Reference Manual, STOP](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf)
  — STOP instruction semantics; not board timing evidence.
- [Pinned Z80 decoder](https://github.com/floooh/chips/blob/9e88298ce56319953ac7a43213a1120359f7a3a6/chips/z80.h)
  and [pinned ymfm traversal](https://github.com/aaronsgiles/ymfm/blob/81aec25ccbb98f4873a255f7551ac4dadac59b4a/src/ymfm.h)
  — implementation ancestry; validate against the actual vendored/patched files.
- [Libretro serialization guidance](https://docs.libretro.com/development/cores/developing-cores/)
  — a serialization-size value must not increase within loaded-content lifetime;
  the local pinned header remains the adapter contract.
- [MAME Save State Fundamentals, historical revision 1831](https://wiki.mamedev.org/index.php?title=Save_State_Fundamentals&oldid=1831)
  — CPU/device/RAM/timing/bank inventory and pointer distinction; do not copy its
  old global-state registration architecture or assume hardware truth.
- [zlib 1.3.1 manual, utility functions](https://zlib.net/manual.html)
  — capacity versus produced length and error categories as C API comparison;
  this does not select compression or inherit zlib's partial-output semantics.
- [WG14 N1570, section 6.2.6.1](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf)
  — C object padding is not a canonical encoding; historical C11 reference,
  not a change to the project's C17 target.
- [RFC 8949 sections 4.2 and 10](https://www.rfc-editor.org/rfc/rfc8949.html)
  — deterministic encoding and bounded hostile-input lessons; no CBOR adoption.
- [RFC 6234](https://www.rfc-editor.org/rfc/rfc6234.html) — SHA-256 specification
  and sample-code notice duties; source selection remains subject to audit.
- [LLVM libFuzzer guidance](https://www.llvm.org/docs/LibFuzzer.html) — narrow
  deterministic targets and minimized regressions; no runtime/fuzz dependency
  addition or exhaustive campaign required.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- Native caller-buffer/result conventions and transactional media validation
  are useful precedent, with existing test allocation and negative controls.
- The owned CPU/private Z80 seams expose state that can inform explicit codecs;
  their in-memory records are not a qualified public encoding.
- ymfm supplies a traversal, while Glueyneo's wrapper owns additional clocks,
  timers, busy state and sample remainder. Its reader zero-fills exhausted input.
- Public sound fixtures, installed consumers, CTest and bounded mutation tools
  provide reusable evidence without another framework.

### Established Patterns

- Opaque instance, explicit ownership, deterministic integer guest time, no core
  filesystem/device/wall-clock services, and independent concurrent instances.
- MVS `gn_image` owns backup-RAM allocation as well as guest state. Existing
  image replacement frees it; restore cannot copy that strategy unchanged while
  promising a retained address. Active chip/output bindings need deliberate
  reconstruction, not pointer serialization.
- Z80 restore currently checks only a version and pin mask. Its decoder control
  fields need semantic validation. Current test allocator coverage does not
  automatically reach the Z80 `calloc` or YM C++ allocation paths.

### Integration Points

- Add the native state contract beside existing lifecycle/execution calls and
  private chip interfaces; maintain all existing ABI values/layouts.
- Place host persistence bookkeeping outside decoded guest state and preserve
  stable backup-RAM backing storage for future frontend retention.
- Add automated public regressions through current local/CI entrypoints and
  keep the selected private scenario opt-in/local. No runtime campaign ran
  during this discussion.
</code_context>

<specifics>
## Specific Ideas

The user's generic fan-out instruction was applied to emulator timing, 2D
video, sound, C/C++ ABI and ownership, parser security, compatibility, host
persistence ordering, testing, build operations, integrator usability and
license/maintenance cost. Unrelated web/UI/3D ecosystems were not imported.

The preference is a smaller, flatter dependency tree: a compact owned codec and
small audited hash primitive before another package. Copied code still requires
immutable provenance, license/notices, known-answer tests and an update owner.
No recommendation is described as perfect or empirically proven before testing.
</specifics>

<deferred>
## Deferred Ideas

- Phase 05: native ACK/epoch protocol, ordered host save writer and crash/fault
  evidence. Phase 04 preserves their ownership boundary without qualifying them.
- Phase 06: actual RetroArch serialization, retained SAVE_RAM/external-write
  behavior, fixed container padding and historical/current-SRAM policies.
- Phase 07: compiled end-user examples, public-source packaging/release gates
  and selected AUD-02/03 repairs.
- Beyond current scope: streaming state API, migrations, full cross-platform
  exchange matrix, compression/frameworks, rewind/netplay, new games and hardware
  profiles. Revisit only for a concrete need and separately allocated work.

No pending todos matched this phase. No new milestone requirement was added.
</deferred>

---

*Phase: 04-native-playable-continuation*
*Context gathered: 2026-10-25*
