<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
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

### the agent's Discretion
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

### Deferred Ideas (OUT OF SCOPE)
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
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| SAVE-01 | A user can reopen supported MVS backup RAM in a fresh process and a guest demonstrably consumes prior guest writes; this claim is separate from restoring a game position with a snapshot. | Fresh reader imports only the envelope and proves changed guest-observable output. [VERIFIED: REQUIREMENTS.md:42-43] |
| SAVE-02 | A native host can distinguish current dirty data from stale, duplicate, reordered or foreign-instance/load/restore-branch acknowledgments, so old work cannot mark newer pending data clean. | Nonwrapping scope/load/branch/mutation/export receipt lineage; disk and ACK state stay separate. [VERIFIED: REQUIREMENTS.md:44] |
| SAVE-03 | A native host has explicit save ownership across reset, failed import/replacement, successful replacement, unload and destruction; reset retains backup RAM and no lifecycle call silently claims a disk commit. | Per-instance ownership outside snapshots and additive checked lifecycle paths. [VERIFIED: REQUIREMENTS.md:45] |
| SAVE-04 | A user of a small reference host persistence path gets ordered commits to one authoritative save slot; tested write/flush/replacement failures and process interruptions preserve the prior committed save or report a detectable incomplete commit, and never acknowledge uncommitted data as durable. | Synchronous staged host transaction, fault injection, process interruption and fresh recovery. [VERIFIED: REQUIREMENTS.md:46] |
</phase_requirements>

# Phase 05: Durable MVS backup RAM — Research

**Researched:** 2026-10-26  
**Domain:** C17 emulator persistence boundary, native save ABI, synchronous host filesystem commits  
**Confidence:** MEDIUM

## Summary

Split persistence ownership into three domains: guest SRAM bytes in the native core, nonrewinding dirty/receipt lineage on the instance, and authoritative disk history in the reference host. The core remains filesystem-independent. The current core has 64 KiB SRAM, unlocked byte and word stores, reset that preserves the array, snapshot restore that copies into it in place, and candidate replacement that swaps only after success. [VERIFIED: src/instance.c:57,102-179,1436-1443,1599-1604,1620-1625,2063-2105,2712-2737,2797-2813,4075-4175]

Plan additive caller-buffer query/export/import/ACK/scope APIs, nonwrapping receipt provenance, a fixed canonical envelope, and a small synchronous Darwin writer. ACK only after all tested commit stages. If failure occurs after replacement, retain pending ownership and report uncertainty. Local syscall acceptance and ordinary reopen succeeded on the current Darwin/APFS host; that evidence does not establish interruption recovery, APFS-wide/device behavior, or power-loss survival. [VERIFIED: local macOS 26.6.2/APFS capability probe, 2026-10-26; CITED: Apple archived fsync(2), fcntl(2)]

**Primary recommendation:** Put guest bytes plus dirty/receipt state in core memory, keep path/slot/file outcomes in the host, and use an exact 96-byte header + 65,536-byte payload. No new dependency. [ASSUMED: proposed implementation derived from D5-01..19]

## Architectural Responsibility Map

| Capability | Primary tier | Secondary | Rationale |
|------------|--------------|-----------|-----------|
| SRAM and mutation tracking | Native core | — | Guest-owned backing array and unlocked byte/word paths. [VERIFIED: src/instance.c:102-179,1436-1443,1620-1625] |
| Save format, receipt and import validation | Native core | Native caller | Current state API provides caller-buffer/no-I/O precedent. [VERIFIED: include/glueyneo/glueyneo.h:111-123,356-383] |
| Slot binding, file writes/recovery, ACK | Reference host | Filesystem | Host owns path and attests commit stages. [VERIFIED: D5-02,D5-05,D5-11..15] |
| Fresh-process guest proof | Test harness | Core + host | Must show actual guest consumption, not byte equality alone. [VERIFIED: D5-16,D5-18; tests/sdk/test_state_exchange.py:25-37] |

## Project Constraints (from AGENTS.md)

- Use owned C17, target-based CMake, CTest and existing pinned Unity; do not add a dependency for this phase. [VERIFIED: AGENTS.md:7-13; D5-03,D5-19]
- Keep the core independent of filesystem/devices/network/secrets/wall clock; use opaque per-instance ownership, explicit buffers/errors and deterministic time. [VERIFIED: AGENTS.md:7-13]
- Audit mutable globals, all SRAM mutation/restore/lifecycle paths; context APIs alone do not prove reentrancy. [VERIFIED: AGENTS.md:7-13]
- Keep durable-save, snapshot, replay and public ABI identities separate; use explicit byte order and bounded resources. [VERIFIED: AGENTS.md:7-13; D5-01..02]
- Use primary sources and exact oracle/input identities; preserve failures and unknown outcomes. [VERIFIED: AGENTS.md:17-21]
- Preserve imported licenses and fixture rights; private saves/media/captures remain outside public Git/CI. [VERIFIED: AGENTS.md:38-42]
- Do not include Phase 06 frontend policy or Phase 07 distribution/AUD work. [VERIFIED: ROADMAP.md:73-82]

## Standard Stack

| Component | Version | Use |
|-----------|---------|-----|
| Native implementation | C17 | Core API, codec, ownership and host writer. [VERIFIED: project C17 build settings; AGENTS.md:7-13] |
| Build/test | CMake 3.20 minimum, CTest, existing Unity | Existing SDK targets and focused CTest. sdk-debug uses Ninja and two jobs. [VERIFIED: CMakePresets.json:3,9,19,24-32] |
| Digest | Existing owned SHA-256 | Envelope corruption detection with domain separation; no new crypto package. Existing RFC known-answer tests cover the primitive. [VERIFIED: src/instance.c:1666-1847; tests/sdk/test_sdk.c:721-765] |
| Host I/O | Darwin C/POSIX interfaces | Exclusive same-directory temp, complete writes, F_FULLFSYNC, checked close, rename, directory fsync, then ACK. Qualify during execution. [CITED: Apple archived open/write/close/fcntl/rename/fsync manuals; local capability probe] |

No external package install is needed. [VERIFIED: D5-03,D5-19]

## Architecture Patterns

### Data flow

~~~mermaid
flowchart LR
  G[Guest SRAM writes] --> C[Core bytes and lineage]
  C -->|caller-buffer export and receipt| H[Single reference host writer]
  H -->|temp, sync, close, rename, directory sync| D[Authoritative save slot]
  H -->|ACK last| C
  D -->|bounded read and validate| H
  H -->|pre-execution baseline import| C
  C -->|fresh guest read| O[Checked guest output]
~~~

Core query/export/import never performs I/O or retains caller pointers; host owns disk status separately from dirty state. [VERIFIED: D5-03,D5-05,D5-08,D5-11..14; include/glueyneo/glueyneo.h:356-383]

### Recommended native API and receipt

Names/layout below are planning proposals, not current API. [ASSUMED]

- gn_mvs_save_info_v1 reports support, semantic save ID, profile/media identity, byte count, dirty state, baseline-known state and scope validity; never fold host file status into this record.
- gn_mvs_save_receipt_v1 is a fixed 56-byte record: uint32 size/reserved, 16-byte caller-issued non-reused scope, then uint64 load generation, restore branch, mutation sequence and export sequence. Assert public size/alignment. Scope uniqueness is a host contract, not authentication.
- gn_mvs_save_query_v1 is side-effect free. gn_mvs_save_export_v1 copies a complete immutable envelope into caller storage and creates/supersedes receipt only after successful validation/copy. Failed export preserves previous receipt eligibility.
- gn_mvs_save_import_baseline_v1 accepts exact envelope bytes only before execution/outstanding host work. Validate everything before copying to existing SRAM backing; failure preserves continuation, bytes, backing address and receipt. Success creates fresh lineage and host-attested baseline.
- gn_mvs_save_ack_v1 accepts only exact latest unconsumed scope/load/branch/mutation/export tuple. Duplicate, stale, reordered and foreign receipts return bounded numeric reasons and never clean.
- gn_mvs_save_scope_renew_v1 runs only after host work is resolved; preserve SRAM, invalidate receipts, reset counters under a fresh scope. On counter exhaustion guest stores continue but persistence ops fail closed until renewal.
- Add checked replacement/unload/destroy calls sharing require-resolved / allow-discard policy and a result that explicitly reports discard. Candidate replacement must finish fallible work before changing old ownership; legacy void destroy remains a documented discard boundary without flush. [ASSUMED; lifecycle constraints locked in D5-10]

Recommended error precedence: pointer/size/alias, unsupported/unloaded medium, envelope/version/identity/integrity, lifecycle/ownership/receipt mismatch, then resource/counter exhaustion. Keep numeric reasons stable and bounded. [ASSUMED]

Store lineage in gn_instance, not gn_image, because restore copies SRAM into the same image and must not rewind ACK ownership. Hook effective unlocked byte/word writes, successful load/replacement, baseline import, successful state restore and checked lifecycle. Failed restore/import/candidate replacement leaves lineage unchanged. [VERIFIED: src/instance.c:181-192,1436-1443,1620-1625,2712-2813,4075-4175; D5-04..10]

### Recommended envelope

Initial layout values are recommendations, not implemented facts. [ASSUMED]

| Offset | Size | Field | Encoding |
|-------:|-----:|-------|----------|
| 0 | 4 | Magic GNSV | Exact bytes |
| 4 | 4 | Envelope version | Big-endian, initial 1 |
| 8 | 4 | Header size | Big-endian, exactly 96 |
| 12 | 4 | Total size | Big-endian, exactly 65,632 |
| 16 | 4 | SRAM payload size | Big-endian, exactly 65,536 |
| 20 | 4 | Durable-save ID | Big-endian, propose initial MVS ID 1 |
| 24 | 4 | Profile ID | Existing loaded MVS profile |
| 28 | 4 | Reserved | Zero |
| 32 | 32 | Normalized media identity | Existing MVS media SHA-256 |
| 64 | 32 | Envelope digest | SHA-256(domain label + header bytes 0–63 + payload) |
| 96 | 65,536 | SRAM | Guest-address byte order; all values valid |

Encode fields explicitly, never dump C struct memory. Reject short/long/trailing data, unknown version/ID, reserved bits, profile/media mismatch and digest before mutation. Keep medium validity and host slot association separately identifiable. Digest detects corruption, not authenticity or disk completion. [ASSUMED design; D5-01..02; current media hash: src/instance.c:1666-1847,2808-2809]

The current compatibility implementation says info.durable_save_id = 0u; and header says zero while no durable format exists. Quote: info.durable_save_id = 0u; [VERIFIED: src/instance.c:4310-4327; include/glueyneo/glueyneo.h:111-123]. Set a nonzero semantic ID only for implemented MVS; diagnostic/unsupported stays explicit. [ASSUMED change; D5-02]

### Mutation, restore and lifecycle

- Current unlocked byte and word stores cover SRAM; word writes store high byte then low byte. Track one mutation per guest store if any byte changes; locked and same-value stores need not dirty. A→B→A remains dirty. [VERIFIED: src/instance.c:1436-1443,1599-1604,1620-1625; D5-06]
- Every successful full-state restore advances persistence branch and marks pending, including equal bytes. Rejected restore changes no ownership. Reset preserves SRAM and ownership, and is never ACK. [VERIFIED: src/instance.c:2063-2105,2834-2838,4075-4175; D5-07,D5-09]
- Candidate replacement initializes new SRAM to zero and swaps only after successful candidate setup; checked lifecycle must preserve prior machine/ownership on failure. [VERIFIED: src/instance.c:2712-2737,2797-2813; D5-10]
- Test all mutation/import/restore/lifecycle seams, including allocation failures and test-only counter exhaustion. Existing restore is staged: after fallible validation, it copies SRAM in place and returns success. [VERIFIED: src/instance.c:4075-4175; D5-17]

### Darwin host transaction and recovery

Use NOT_COMMITTED, COMMITTED and OUTCOME_UNCERTAIN plus stage. One writer per slot, max one unresolved commit; hold exact exported bytes immutable and resolve old work before new commit, slot/branch/scope change, or teardown. [VERIFIED: D5-05,D5-11..15]

Recommended order: bounded read; distinguish ENOENT from invalid existing file; create exclusive temp in same directory; complete write loop with short-write/EINTR handling; F_FULLFSYNC; checked close; atomic rename; containing-directory fsync; ACK last. Ignore orphan temps on startup; never auto-promote them. [ASSUMED sequence; Apple sources cited below]

Pre-rename failure is not committed and should preserve the old target under tested assumptions. After rename, directory-sync or ACK failure may leave complete new file visible; report uncertain, keep pending and block transitions until explicit retry/reconciliation. Do not say old survived, roll back blindly or infer completion from reopen. [VERIFIED: D5-12..14]

Active SDK quote: #define F_FULLFSYNC     51              /* fsync + ask the drive to flush to the media */. [VERIFIED: active macOS SDK sys/fcntl.h:259] Local 2026-10-26 APFS probe accepted exclusive temp creation, 65,536-byte write, F_FULLFSYNC, checked close, same-directory rename, directory fsync and reopen/compare. This proves call acceptance and ordinary reopen only, not interruption recovery or physical power-loss durability. [VERIFIED: local probe]

Apple archived fsync/fcntl docs are historical. Current Apple reducing-disk-writes guidance concerns iOS and describes F_FULLFSYNC as best-effort there; do not infer macOS failure or universal guarantee. Initial host qualification is Darwin/local filesystem only and must record stages/loss window. No silent weaker fallback or per-store/frame flush. [CITED: Apple archived fsync/fcntl; Apple reducing disk writes; D5-12..15]

## Don't Hand-Roll

| Problem | Avoid | Use |
|---------|-------|-----|
| Hash | New crypto package | Existing owned SHA-256 with domain separation and KATs. [VERIFIED: src/instance.c:1666-1847; tests/sdk/test_sdk.c:721-765] |
| Core persistence | Filesystem abstraction, stream callbacks, async writer | Caller-buffer transfer; filesystem stays in reference host. [VERIFIED: D5-03,D5-11] |
| One-format parser | General serialization framework | Fixed exact header and bounded payload. [ASSUMED; D5-01] |
| Recovery | Database/journal/queue framework | Single writer, temp/sync/rename/directory-sync, explicit uncertainty. [VERIFIED constraints: D5-11..15] |

**Key insight:** A core ACK transition is distinct from host disk history. A digest or readable replacement does not prove completion of the commit protocol. [VERIFIED: D5-05,D5-08,D5-13..14]

## Common Pitfalls

- Put lineage in image/snapshot state: restore can rewind it. [VERIFIED: src/instance.c:181-192,4075-4175]
- Mark clean on export/reset: both are not ACK. [VERIFIED: D5-05,D5-09]
- Prove bytes only: guest startup can mask missing import; controls must fail at the exact guest output assertion. [VERIFIED: D5-16,D5-18]
- Call post-rename failure preserved-old: outcome is uncertain; block transitions. [VERIFIED: D5-13..14]
- Only test stale ACK: stage-control old writer and prove it cannot publish past branch/slot barrier. [VERIFIED: D5-18]
- Treat digest as trust: it detects corruption only. [VERIFIED: D5-01..02]
- Turn corrupt/unreadable existing file into defaults: only absent file means fresh. [VERIFIED: D5-08,D5-14]

## Code Examples

Proposed public receipt layout, not current API:

~~~c
typedef struct {
    uint32_t size;
    uint32_t reserved;
    uint8_t scope[16];
    uint64_t load_generation;
    uint64_t restore_branch;
    uint64_t mutation_sequence;
    uint64_t export_sequence;
} gn_mvs_save_receipt_v1;
~~~

Validate exact size and reserved-zero. Fail counters before wrap; renewal requires new host scope after resolving file work. [ASSUMED design; D5-04..06]

~~~c
gn_mvs_save_query_v1(instance, &info, sizeof(info));
gn_mvs_save_export_v1(instance, bytes, capacity, &written,
                      &receipt, sizeof(receipt));
result = host_commit_one_slot(bytes, written); /* retain exact bytes */
if (result == COMMITTED)
    gn_mvs_save_ack_v1(instance, &receipt, sizeof(receipt));
/* NOT_COMMITTED: no ACK. UNCERTAIN: block transitions and reconcile. */
~~~

Names are proposals. Export/destroy do no filesystem work; only a completed host sequence ACKs. [ASSUMED; D5-03,D5-05,D5-10..13]

## State of the Art

Use canonical fixed encoding and explicit byte order for one supported medium; separate file sync, namespace replacement, directory sync and ACK. POSIX names alone do not establish equal guarantees across systems. [VERIFIED: AGENTS.md:7-13; CITED: Apple archived manuals, SQLite Atomic Commit] No physical power-loss or non-Darwin claim is in scope. [VERIFIED: D5-15]

## Assumptions Log

| # | Claim | Risk if wrong |
|---|-------|---------------|
| A1 | 96-byte header and initial save ID 1 are suitable first-format values. | Compatibility policy change after release. |
| A2 | 16-byte host scope plus four 64-bit counters is sufficient. | Scope reuse is caller responsibility. |
| A3 | F_FULLFSYNC, close, rename and directory fsync is useful initial Darwin sequence. | Execution may reveal stage failure; report narrowly. |

All are bounded design/execution checks within locked choices, not product questions. [ASSUMED]

## Open Questions

1. During execution, record OS/filesystem and injected first-create/replacement outcomes including failure after rename; uncertainty stays explicit. [CITED: Apple archived fsync/rename; local probe]
2. Extend existing rights-audited guest or add original source; prove two distinct saved values affect guest output and no-import/wrong-value controls fail there. [VERIFIED: tests/fixture/rights-manifest.json:59-90; D5-16]
3. Measure bounded test time, fixture size and process limits when implemented. No lifetime quotas or human UAT. [VERIFIED: D5-19]

No product decision remains open. [VERIFIED: phase 05 context discretion/reopening conditions]

## Environment Availability

| Dependency | Required by | Available | Version / observation | Fallback |
|------------|-------------|-----------|-----------------------|----------|
| CMake | Build | Yes | 4.4.3 | — |
| CTest | Tests | Yes | 4.4.3 | — |
| Apple Clang | C17 | Yes | 21.0.0 | — |
| Python 3 | Process supervisor | Yes | 3.14.4 | Configured Python |
| Ninja | sdk-debug | Yes | 1.13.2 | Install/provision if absent; preset selects Ninja. [VERIFIED: CMakePresets.json:9] |
| Darwin local FS | Host qualification | Yes | macOS 26.6.2, APFS; calls and reopen passed | Other platforms/filesystems remain unqualified. |

Tool versions and filesystem observation are local environment probes collected 2026-10-26. Probe does not prove interruption recovery/durability. diskutil info failed, so it gives no observation. No external packages needed. [VERIFIED: local probe; D5-15]

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | CTest + existing Unity, C17 SDK. [VERIFIED: current CMake setup; AGENTS.md:7-13] |
| Config | CMakeLists.txt, CMakePresets.json, tools/verify_sdk.py; no save targets yet. [VERIFIED: CMakeLists.txt:1045-1089; phase context] |
| Quick command | cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(api|receipts|lifecycle|process|host_faults|recovery)$' --output-on-failure |
| Full suite | python3 tools/verify_sdk.py; inspect options and add focused route during implementation. |

Command is a proposal, not run. Existing state CTest has continuation, controls, isolation, repeat, hostile, OOM and process tests. [VERIFIED: CMakeLists.txt:1045-1089]

### Phase Requirements → Test Map

| ID | Behavior | Test type | Command | Exists |
|----|----------|-----------|---------|--------|
| SAVE-01 | Fresh process imports only save; guest consumes two values; controls fail exact guest assertion. | Guest/process | ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure | No — Wave 0 |
| SAVE-02 | Write-after-export, A→B→A, re-export, stale/foreign/duplicate/reordered ACK, restore branch, scope exhaustion. | Unity API | ctest --preset sdk-debug --no-tests=error -R '^sdk_save_receipts$' --output-on-failure | No — Wave 0 |
| SAVE-03 | Reset, import/replacement failures, success, unload/destroy disposition and restore ownership. | Unity lifecycle/fault injection | ctest --preset sdk-debug --no-tests=error -R '^sdk_save_lifecycle$' --output-on-failure | No — Wave 0 |
| SAVE-04 | Write/file-sync/close/replace/dir-sync failures and real stage-handshake interruption/recovery; no false ACK. | Host/process recovery | ctest --preset sdk-debug --no-tests=error -R '^sdk_save_(host_faults|recovery)$' --output-on-failure | No — Wave 0 |

### Wave 0 Gaps

- Add public save API/types and codec/host separation.
- Add Unity target such as tests/sdk/test_save.c and CTest sdk_save_api, sdk_save_receipts, sdk_save_lifecycle.
- Add bounded C writer/process harness with deterministic stage pipes, not sleeps.
- Extend/create rights-audited public MVS guest; update rights-manifest.json and ORACLE.md; generated media stays build-local.
- Add durable save contract docs and update compatibility/ownership docs.
- Add Darwin capability report and fault injection. No new framework/package.

### Sampling Rate

Per task: focused API/lifecycle or host/process target. Per wave: save CTest group. Phase gate: save tests plus current SDK verification; zero required human UAT. [VERIFIED: D5-19]

## Security Domain

No network/auth/session/secrets. Relevant surface is file path, parser, receipt replay and host failure reporting. [VERIFIED: AGENTS.md:7-13; D5-03,D5-11..14]

| ASVS 5.0 area | Applies | Control |
|---------------|---------|---------|
| V2 Validation and Business Logic | Yes | Strict sizes, IDs, reserved fields, digest and receipt state before mutation. [CITED: OWASP ASVS 5.0 taxonomy] |
| V5 File Handling | Yes | Host-controlled directory, exclusive temp, bounded operations, explicit stage errors. [CITED: OWASP ASVS; D5-11..14] |
| V11 Cryptography | Limited | SHA-256 is integrity only, not authenticity/encryption. [CITED: OWASP ASVS; D5-01] |
| V14 Data Protection | Yes | Keep user saves/private media out of public Git; no confidentiality claim. [CITED: OWASP ASVS; AGENTS.md:38-42] |

Threats include corruption, malicious rewrite, stale/replayed receipt, oversized files, path/symlink confusion and false ACK. Controls are parser bounds, receipt lineage, trusted path, exclusive temp and ACK-last. [VERIFIED: D5-01,D5-04..05,D5-11..14; CITED: Apple open(2), OWASP ASVS]

## Sources

All web references accessed 2026-10-26.

- Apple archived write/open/close/fcntl/rename/fsync manuals:
  https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/write.2.html
  https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/open.2.html
  https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/close.2.html
  https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fcntl.2.html
  https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/rename.2.html
  https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html
  Used for short writes, exclusive creation, close errors and historical file/dir sync and rename semantics. Archive is not current APFS/device evidence. [CITED]
- Apple, Reducing disk writes: https://developer.apple.com/documentation/xcode/reducing-disk-writes — current iOS-scoped best-effort and latency guidance; do not generalize to macOS. [CITED]
- SQLite Atomic Commit: https://www.sqlite.org/atomiccommit.html — fault ordering/recovery reasoning only; no SQLite architecture/dependency guarantee. [CITED]
- OWASP ASVS 5.0.0, published 2025-05-30: https://asvs.owasp.org/ and https://cornucopia.owasp.org/taxonomy/asvs-5.0 — validation, file handling, cryptography, data protection. [CITED]
- Active macOS SDK sys/fcntl.h:259 and local APFS probe: #define F_FULLFSYNC     51              /* fsync + ask the drive to flush to the media */. No personal absolute path or machine identifier included. [VERIFIED]
- In-repo: src/instance.c, include/glueyneo/glueyneo.h, CMakeLists.txt, CMakePresets.json, tests/sdk, tests/fixture and phase documents cited inline.

### Limits

Apple manpages are archived; SDK/probe establish local availability and call acceptance only. Apple disk-write page is iOS-scoped. Probe did not test interruption or power loss. SAVE-04 execution must retain these limits.

## Metadata

- Standard stack: HIGH — local C17/CMake/CTest/Unity and hash sources checked. [VERIFIED]
- Architecture: HIGH — D5 decisions locked and code seams opened. [VERIFIED]
- Darwin durability: MEDIUM — archived docs, current SDK and ordinary call acceptance; no interruption/power-loss evidence. [CITED]
- Pitfalls: HIGH — derive from locked decisions and current write/restore flow. [VERIFIED]
- Research date: 2026-10-26.
- Recheck Darwin sync guidance and SDK during execution.

