# Phase 05: Durable MVS backup RAM - Context

**Gathered:** 2026-10-26
**Status:** Discussion decisions captured; ready for planning. No Phase 05 implementation or runtime qualification performed.

<domain>
## Phase Boundary

Native hosts retain the existing modeled 64 KiB MVS backup RAM across fresh
processes, with nonrewinding save ownership and one ordered authoritative disk
history. Phase 05 owns SAVE-01–04. The approved requirements and acceptance
interpretation remain unchanged. Persistence restores this medium, not CPU
position or a whole-machine snapshot. No memory cards, new games, BIOSes, board
profiles, private-game save feature or hardware-fidelity claim is added.

Phase 04's accepted full guest rollback includes historical SRAM; host save
ownership never rolls back. Actual RetroArch SRAM/state policies belong to
Phase 06. SDK/package delivery and AUD-02/03 belong to Phase 07. This discussion
does not reopen accepted Phase 04 evidence or start planning/execution.
</domain>

<decisions>
## Implementation Decisions

The user requested all relevant decisions, independent role analysis, primary
sources and adversarial synthesis, and directed the agent to follow the coherent
recommendations. These are delegated discussion decisions, not individually
answered interview questions or claims of implemented behavior. Three read-only
specialist reviews covered native ownership/lifecycle, host commits/recovery,
and causal evidence; the evidence reviewer also challenged the combined policy.
No automatic advancement or model configuration was changed.

### Medium, compatibility and native transfer

- **D5-01:** Persist only the modeled 65,536 SRAM bytes, in guest-address byte
  order, independently of transient machine state. Use a small owned canonical
  envelope with a distinct durable-save/medium-layout identity, exact bounded
  length, explicit byte order, deterministic reserved fields and an integrity
  check covering interpretation-relevant metadata as well as SRAM. Reuse the
  existing owned SHA-256 primitive when suitable rather than
  add a crypto/serializer dependency. All SRAM byte values are valid guest
  data; validation concerns the envelope and supported medium, not speculative
  game-specific checksums. Integrity is neither authenticity nor evidence of
  disk completion. No raw external-emulator interchange is promised.
- **D5-02:** Keep durable-save compatibility independent of snapshot format,
  replay behavior, public ABI, source SHA and package version. Expose supported
  save identity only where implemented; unsupported profiles remain explicit.
  Do not invalidate a save solely because an unrelated snapshot/replay identity
  changes. MVS SRAM is modeled board storage. The reference host uses an explicit
  slot, conservatively associated with its loaded media/profile; that is host
  policy, not a hardware per-game invariant. Keep medium validity and slot/media
  association checks separately identifiable, with one clearly owned bounded
  metadata layout rather than competing save parsers. Exact fields belong to
  research/planning; no board-sharing or cross-profile migration is qualified.
- **D5-03:** Add a compact versioned native query/export/import/ACK surface with
  caller-owned buffers, explicit sizes and actionable bounded numeric reasons.
  Define null/zero/short/oversized/trailing/alias cases and output behavior.
  Export copies immutable transfer bytes, retains no caller pointer, never
  makes data clean and performs no guest execution or I/O. Failed export leaves
  prior receipt eligibility intact. Validate imports completely before copying
  into existing SRAM backing; rejection preserves guest continuation, bytes,
  addresses and ownership. Keep one caller per instance. No blob allocator,
  stream callbacks, filesystem, clocks, network or background writer in core.
  Allow recovery export from a faulted loaded machine when SRAM/ownership are
  still valid; do not inherit the full-snapshot capture fault prohibition blindly.

### Nonrewinding ownership and acknowledgments

- **D5-04:** Bind receipts to a caller-issued, explicitly non-reused instance
  lifetime ownership scope plus core-maintained load/restore-branch, mutation
  and export lineage. Distinct/recreated instances require distinct scopes even
  when allocators reuse addresses. Scope uniqueness is an explicit host
  obligation; it is not cryptographic authentication. Keep this bookkeeping out
  of guest snapshots and durable files. Do not derive provenance from addresses,
  media hashes alone, wall clock, core RNG or hidden mutable global counters.
- **D5-05:** Only the latest successfully issued, unconsumed export receipt
  matching current scope/load/branch/mutation may ACK. Successful re-export
  supersedes older receipts even for equal bytes. Duplicate, stale, reordered
  and foreign receipts fail without cleaning newer pending work. ACK means the
  host asserts the exact exported bytes completed its documented commit
  protocol; the core cannot independently verify that assertion. Failed host
  I/O never earns an ACK. Superseding a receipt does not cancel host disk work.
- **D5-06:** Track effective guest byte changes through both unlocked byte and
  word write paths. Locked writes and same-value stores need not dirty data.
  A→B→A remains a mutation history and never revives A's old receipt. Check any
  other mutation path in the inventory. Never suppress a guest write or turn
  bookkeeping exhaustion into a guest bus fault. Counters must not wrap into
  reused receipt identities: fail persistence operations conservatively, retain
  pending data and offer explicit fresh-scope renewal that preserves SRAM and
  invalidates prior receipts after host work is resolved. Exercise exhaustion
  through test-only hooks. Native write tracking does not qualify Phase 06's
  externally writable SAVE_RAM interface.
- **D5-07:** Every successful full-state restore creates a new persistence
  branch, invalidates earlier receipts and conservatively marks restored SRAM
  pending, including equal-byte restores. It never restores historical ACK
  ownership or commits disk data. Rejected restore preserves current receipts
  and dirty state. The reference host resolves outstanding disk work before
  restore, then treats publishing restored historical SRAM as an explicit
  intentional rollback policy; it promises no automatic preservation of newer
  disk history under intentional rollback.

### Baseline import, lifecycle and loss boundaries

- **D5-08:** Distinguish trusted committed-baseline import from snapshot restore
  or arbitrary runtime SRAM replacement. The reference path imports a fully
  validated authoritative save at a dedicated startup/pre-execution boundary
  with no outstanding host work. Successful baseline import installs bytes in
  place, starts fresh receipt lineage and establishes the host-attested clean
  baseline. Envelope validity alone cannot establish durability. Merely being
  clean is insufficient permission to import. Do not add general mid-execution
  save import without a concrete need. Failed import is atomic. A missing first
  save is an explicit fresh-medium outcome; corrupt, unreadable or incompatible
  existing files fail visibly and must not silently become defaults.
- **D5-09:** Reset, including the modeled watchdog reset, retains SRAM and host
  pending ownership. Resetting transient chips or the unlock latch is no ACK.
  Distinguish clean/no pending guest changes, an affirmatively imported or ACKed
  durable baseline, and outstanding/unresolved host disk work. New zero-filled
  SRAM is not evidence that a durable file exists. None of those flags may be
  used as a substitute for the others.
- **D5-10:** Preserve existing ABI and legacy call signatures, including void
  destruction. Supply an additive checked lifecycle/preflight route as needed,
  and make the reference host finish saving or deliberately discard pending
  data before successful content replacement, unload or destruction. Explicit
  discard reports data loss policy, never durable completion. Legacy destroy
  remains a documented discard boundary with a host save-or-discard obligation;
  it does no hidden flush and cannot pretend to return an unsaved-data failure.
  Do not silently change all legacy loads/unloads to a new persistence mode.
  Failed candidate replacement preserves the prior usable machine and pending
  ownership. The checked path must not discard the old owner before fallible
  candidate work succeeds. No teardown/discard route cancels an already allowed
  file replacement; unresolved host work must first reach a known outcome.

### Reference host commits and recovery

- **D5-11:** Use a small synchronous C reference host, with one ordered writer
  per authoritative slot and at most one unresolved commit. Hold the export
  bytes unchanged through completion. Finish or reconcile old work before new
  publication, content/slot changes, scope renewal, restore branch changes or
  teardown. Serialize actual file operations, not just ACK processing. No async
  queue, database, journal framework, cloud merge or second authoritative writer
  is needed. State the single-writer/trusted-directory precondition explicitly.
- **D5-12:** Commit through exclusive temporary creation in the target directory,
  complete writes with short-write/interruption handling, the tested file-sync
  operation, checked close, atomic target replacement and the required tested
  namespace-sync step; ACK last. Never truncate the authoritative file in place.
  Bound reads, temporary files and cleanup. Use checked host-controlled paths;
  do not claim protection against arbitrary hostile concurrent directory edits.
  Resolve platform-specific sync semantics during research and prove the
  implemented sequence rather than treating a portable function name as proof.
- **D5-13:** Report at least not-committed, committed, and outcome-uncertain,
  identifying the failed stage. Before publication, preserve the prior usable
  target under the tested assumptions. After replacement succeeds, a later
  sync/close/ACK failure may leave a complete new file visible: retain pending
  ownership, report uncertainty and block transitions until bounded explicit
  retry/reconciliation. Do not claim the old target survived, roll it back
  blindly, or ACK solely because the new file can be read. A commit completed
  before a process dies prior to ACK is valid disk history; a new process imports
  it with fresh ownership instead of resurrecting the dead process's tokens.
- **D5-14:** On startup validate the authoritative target completely. Ignore
  orphan temporary files; never auto-promote one merely because its checksum is
  valid. Distinguish absent first save from invalid existing data. Test first
  file creation separately from replacement. Recovery must yield the prior
  committed save, a valid new save where the stage permits it, or a detectable
  incomplete/error outcome; it must not silently bless corrupted/truncated data.
- **D5-15:** Initial host commit qualification targets the actual Darwin host
  and local filesystem exercised during execution. Record OS/filesystem,
  synchronization capabilities, tested stages and remaining loss windows then;
  do not infer APFS, Linux/Windows support or universal device durability now.
  Keep native C portability intact and add named other-platform evidence only
  when existing infrastructure can exercise it proportionately. Fresh-process
  reopening and process interruption are the intended claims, not physical
  power-loss survival. Do not flush on every guest store or frame by default.

### Causal evidence, regressions and cost

- **D5-16:** Use the same immutable original MVS guest for at least two distinct
  input-selected saved values. Guest execution must perform the actual unlocked
  SRAM stores. The reference host commits, the writer exits, and a genuinely
  fresh reader process loads media plus only the durable save, with no snapshot.
  Before initialization/new writes can mask missing data, guest reads must
  change a checked observable output. Include asymmetric bytes, distinct offsets
  and storage boundaries. No-import and different-valid-value controls must
  fail that specific guest-output assertion. Host byte equality, a nonzero frame,
  crashes or timeouts are not substitutes. Keep source/rights/oracle ancestry.
- **D5-17:** Automate write-after-export, A→B→A, repeated export, duplicate and
  reordered ACK, foreign instance and recreated-address ownership, reload,
  equal-byte restore, old-state-after-new-save, ACK-after-restore, reset/watchdog,
  explicit discard and counter-exhaustion cases. For rejected save/state imports
  and failed replacements, check usable future guest behavior, SRAM contents,
  backing address and receipt eligibility, not just return codes. Include
  relevant allocation failure and bounded malformed/size/identity/integrity
  mutations. Reuse Phase 04 tests rather than rerun unrelated campaigns.
- **D5-18:** Independently test disk history and ACK status. Inject short/failed
  writes, file-sync, close, replacement and namespace-sync failures, including
  failure after a successful replacement. Interrupt real writer subprocesses
  at deterministic stage handshakes, not timing sleeps, and recover in another
  process. Prove old work cannot land after a branch/slot barrier. Negative
  controls must detect skipped import, false ACK after failed commit, stale
  cleaning and obsolete final disk publication at their intended assertions.
- **D5-19:** Reuse CTest/Unity, current local SDK verification and suitable
  existing CI lanes. Keep fixture generation, subprocess time/output/file sizes,
  emulated execution and memory bounded per invocation; measure heavy cases
  before expanding CI. No lifetime run quotas, fresh permissions per rerun or
  new evidence framework. Target zero required human UAT. Public fixtures prove
  this emulator's persistence; private media/outputs stay local, and the selected
  private scene need not demonstrate an invented save feature.

### Agent discretion and reopening conditions

Exact additive names/types, token widths, envelope fields, save-slot metadata
placement, small private module boundaries, error precedence, test seeds,
stage-handshake mechanics and measured resource bounds belong to research and
planning within the decisions above. Fix stale API comments when changing their
owning behavior. Prefer owned C17 and the existing audited primitives; no new
dependency is justified. A small audited copied helper still needs provenance,
notices, ownership and tests. The approved isolated ymfm exception remains.

Confidence is high in ownership/order/causal-proof policy and medium in exact
Darwin flush/recovery behavior until exercised. Reopen if safe receipt provenance
requires detecting caller scope reuse beyond the stated host contract, the
existing lifecycle cannot express save/discard without losing failure atomicity,
the tested filesystem cannot support a truthful commit/recovery outcome, causal
guest observations cannot distinguish lost persistence, or measured synchronous
cost harms a real consumer. Owned receipt capabilities or another explicitly
tested host strategy are alternatives; do not silently weaken SAVE-01–04 or
introduce broad compatibility promises. No unresolved product preference remains
after the user's delegated synthesis; these implementation evidence gaps remain.
</decisions>

<canonical_refs>
## Canonical References

Downstream agents MUST read current scope and applicable implementation refs.
Historical documents establish only their recorded identities.

### Current scope and provenance

- `AGENTS.md` — host/core separation, rights, dependency and workflow boundaries.
- `.planning/PROJECT.md` — shared product and accepted Phase 04 baseline.
- `.planning/METHODOLOGY.md` — role synthesis, ordinary development, automated
  acceptance and named workflow/model pauses.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` — active position.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md` — SAVE-01–04,
  acceptance interpretation and exclusions.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md` — Phase 05 goal
  and boundaries with Phases 04, 06 and 07.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-CONTEXT.md`
  — carried-forward decisions, not current implementation status.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-VERIFICATION.md`
  and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-UAT.md`
  — accepted continuation identity and reopening limits.
- `.planning/preparation/README.md` and `.planning/preparation/DECISIONS.md` —
  dated evidence policy and decision provenance.
- `.planning/preparation/2026-10-25-continuation-persistence-direction.md` —
  prior primary-source tradeoffs and host durability transfer limits.
- `.planning/preparation/2026-10-25-continuation-frontend-research.md` — future
  retained-pointer/external-write constraints; actual consumer remains Phase 06.

### Runtime and reusable evidence

- `include/glueyneo/glueyneo.h` — additive ABI and caller-buffer conventions.
- `src/instance.c` and `src/sdk_private.h` — SRAM allocation/writes/reset,
  transactional replacement, state commit, current ownership and SHA-256.
- `docs/native-state.md` and `docs/state-inventory.md` — current snapshot and
  future-affecting state contracts; durable-save identity is currently unsupported.
- `docs/ownership-and-errors.md` and `docs/testing.md` — lifecycle/error and
  recurring verification conventions.
- `tests/fixture/public_sound_guest.c`, `tests/fixture/test_public_sound_guest.c`,
  `tests/fixture/rights-manifest.json` and `tests/fixture/ORACLE.md` — original
  GNMV source/guest emitters, rights and causal-oracle limits.
- `tests/sdk/state_fixture.h`, `tests/sdk/test_state.c`,
  `tests/sdk/state_process.c` and `tests/sdk/test_state_exchange.py` — loaded
  MVS fixture, witness/address checks and bounded fresh-process patterns.
- `tests/fuzz/state_oom.c`, `tests/fuzz/state_mutation.c` and
  `tests/fuzz/verify_state_controls.py` — failure atomicity and meaningful
  negative-control conventions.
- `CMakeLists.txt`, `CMakePresets.json`, `tools/verify_sdk.py` and
  `.github/workflows/ci.yml` — existing test/build/CI integration; extend
  proportionately rather than introduce another runner system.

### External primary sources inspected 2026-10-26

- [Linux write(2)](https://man7.org/linux/man-pages/man2/write.2.html),
  [fsync(2)](https://www.man7.org/linux/man-pages/man2/fsync.2%40%40man-pages.html)
  and [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html) — short
  writes, delayed failures, file versus directory sync and replacement semantics
  for Linux, not Darwin qualification.
- [Apple archived fsync(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html)
  and [rename(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/rename.2.html)
  — historical sync/drive-flush and rename documentation; not a current
  filesystem/device receipt.
- [Apple reducing disk writes](https://developer.apple.com/documentation/xcode/reducing-disk-writes)
  — best-effort persistence and write-cost guidance; not an exercised claim.
- [SQLite atomic commit](https://www.sqlite.org/atomiccommit.html) — ordering,
  filesystem assumptions and crash-test reasoning; transfer those principles,
  not its journal architecture, dependency or durability guarantees.

Web pages are dated discovery references, not dependency pins. Open Group rename
pages returned 403 to the orchestrator; one man7 fsync URL timed out. No factual
claim relies on those failed fetches. Recheck concrete platform calls against
the execution environment during research.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- `src/instance.c` already allocates zero-filled 64 KiB SRAM, applies unlocked
  guest byte/word stores, retains SRAM on reset, and restores snapshot SRAM into
  its existing backing. It also contains the owned SHA-256 implementation.
- Original GNMV sound guest emitters and MVS state fixtures can support a focused
  persistence guest. The simpler GNFX tracer does not map MVS backup RAM.
- Current process exchange harness provides separate terminated producers and
  consumers, bounded observations and source/build identity reporting.

### Established Patterns

- Opaque per-instance state, caller buffers, staged fallible work before commit,
  fixed-width explicit-byte-order codecs and test-only fault hooks.
- Existing independent witness/address checks and negative controls require the
  named assertion to fail; crashes/timeouts do not count as detection.
- Rights-audited generated fixtures remain build output, not committed media.

### Integration Points and Current Gaps

- Hook guest SRAM mutations, successful state commit, load/replacement/reset and
  explicit lifecycle policy without serializing host ownership.
- Current load/unload/destroy free images; there is no save/ACK protocol, durable
  parser or reference host writer. `durable_save_id` currently remains zero.
- Preserve SRAM backing for Phase 06, but do not claim frontend raw writes,
  autosave or retained-pointer policy from native evidence.
</code_context>

<specifics>
## Specific Ideas

The decisive example is guest write A → commit → writer exits → fresh guest
reads A, then repeat with distinct input-selected B and causal failure controls.
The decisive ordering attack is old export A allowed to write → restore branch B
→ commit B → A lands last: stale-ACK rejection alone must not pass this test.
The ambiguous commit example is successful replacement followed by failed
namespace sync; it cannot be reported simply as preserved old data.
</specifics>

<deferred>
## Deferred Ideas

- Actual pinned RetroArch state/SRAM policies and external raw memory writes —
  Phase 06, not an inherited native ACK guarantee.
- Installed examples, intended distributable and AUD-02/03 repairs — Phase 07;
  the minimal functioning reference host/proof needed for SAVE-01/04 stays here.
- Multiple writers, asynchronous queue frameworks, cloud merging, database,
  general migration, external-emulator save interoperability, memory cards,
  universal power-loss guarantees and broader platform/hardware support —
  outside this phase; reopen only from a real scoped need and evidence.

No matching todos or existing Phase 05 SPEC/context/plans/checkpoint were found
at initialization. No new product scope was added.
</deferred>

---

*Phase: 05-durable-mvs-backup-ram*
*Context gathered: 2026-10-26*
