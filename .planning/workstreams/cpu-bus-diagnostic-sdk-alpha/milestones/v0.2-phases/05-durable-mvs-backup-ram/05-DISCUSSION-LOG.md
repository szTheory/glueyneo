# Phase 05: Durable MVS backup RAM - Discussion Log

> **Audit trail only.** Do not use as input to planning, research or execution
> agents. Decisions are captured in CONTEXT.md; this log preserves alternatives.

**Date:** 2026-10-26
**Phase:** 05-durable-mvs-backup-ram
**Areas discussed:** save medium/compatibility, native ownership/ACKs,
baseline import/lifecycle, ordered disk commits/recovery, causal evidence/cost.

## Authority and method

The user invoked `$gsd-discuss-phase 05 --ws cpu-bus-diagnostic-sdk-alpha`, then
requested all relevant decision points, breadth/depth through appropriate roles,
primary-source research, adversarial review and coherent recommendations to
automatically follow. The user's direction delegated the decisions within this
discussion; no individual multiple-choice questions were presented or answered.
Do not misread the selections below as separate user responses. No `--auto`
chain or config change was enabled, and planning/execution were not started.

The installed runtime proved `@opengsd/gsd-core`; standard discuss workflow and
its templates were used, with the delegated direction replacing the interactive
question loop. No USER-PROFILE advisor file, existing Phase 05 context/plans/SPEC,
interrupted checkpoint or matching todo was found. Pre-discuss hooks were empty.
Prior Phase 04 decisions and acceptance, current requirements, project method,
dated preparation and actual source were read. There were no codebase maps;
the source scout used the fallback. Existing unrelated workspace edits were
excluded from this step.

Three independent read-only specialist tasks ran using the inherited session
model: native C/ABI/ownership/lifecycle, reference-host disk commits/recovery,
and public causal evidence/adversarial testing. These were focused analytical
reviewers, not gsd-phase-researcher/planner/executor handoffs; this is not the
later formal research step. The evidence reviewer then challenged the combined
policy and the context artifact. All specialists reported no runtime tests or
file modifications. Relevant lenses included emulator semantics, C/ABI and
ownership, security, persistence, determinism, host usability, portability,
testing/oracles, CI cost, maintainability and dependency/rights obligations.
UI, graphics engines and unrelated language ecosystems did not change these
save-contract choices and were not researched as filler.

## Save medium, representation and compatibility

| Option | Benefit / cost | Selected |
|---|---|---|
| Small canonical save envelope plus modeled SRAM | Bounded validation, independent save identity and metadata integrity; small owned codec | Yes |
| Exact raw SRAM only | Simplest interchange bytes; no native format/identity/corruption distinction | No; conventional frontend remains Phase 06 |
| Whole-machine snapshot as durable save | Reuses state codec but conflates game position, replay and medium compatibility | No |
| Serializer/compression/database dependency | Supplies broader machinery but adds tree and unneeded contracts | No |

**Delegated selection:** D5-01–03. Reuse current owned byte-order/SHA-256
primitives. Board SRAM is not inherently per-game; the reference host's
conservative media-scoped slot is a documented policy. Keep durable-medium
compatibility independent from snapshot/replay/source/package identities.

**Adversarial findings:** Arbitrary SRAM bytes are legal; do not invent
game-specific validation. Integrity must cover metadata too. A valid digest
cannot prove authenticity, redistribution rights, slot ownership or commit.
Exact metadata layout is deferred to research/planning, with one owned parser.

## Ownership provenance, mutations and ACKs

| Option | Benefit / cost | Selected |
|---|---|---|
| Host-issued unique lifetime scope plus local lineage | Explicit provenance without clocks/RNG/globals; caller must not reuse scope | Yes |
| Owned ref-counted receipt capabilities | Strong internal lifetime ownership; extra objects, allocation and release APIs | Alternative if explicit host scope is insufficient |
| Instance address or local generation alone | Small but collides across instances or allocator address reuse | No |
| Hidden process-global counter, clock or random core ID | Additional global/host dependence and race or collision concerns | No |
| Byte digest as ACK ownership | Detects bytes but cannot distinguish branches, equal-byte mutations or owners | No |

**Delegated selection:** D5-04–07. Latest successful unconsumed export only;
re-export supersedes its predecessor, failed export does not. Effective changes
dirty SRAM; A→B→A never revives old ACKs. Every successful state restore creates
dirty fresh lineage, including equal bytes; rejection preserves eligibility.
Counter exhaustion fails persistence conservatively without altering guest
write semantics. ACK is a host assertion, not core filesystem verification.

**Adversarial findings:** An address can be reused after destruction. Two
identical instances can share bytes/counters. Tokens must be excluded from
snapshots/files. Caller scope uniqueness is a trust contract, not something a
global-free core can independently guarantee against dishonest reuse.

## Committed baseline, reset and lifecycle

| Option | Benefit / cost | Selected |
|---|---|---|
| Explicit startup baseline import and additive checked host lifecycle | Preserves legacy ABI and failure atomicity; explicit save/discard obligations | Yes |
| Permit baseline import whenever dirty is false | Convenient but admits old outstanding work and runtime consistency hazards | No |
| Change all legacy load/unload/destroy semantics | Uniform enforcement but breaks existing callers; void destroy cannot report refusal | No |
| Destructor flush | Appears convenient but hides core I/O, failure and loss windows | No |
| Retained committed SRAM copy for equality-based cleaning | Can reduce redundant commits; extra authority/copy and subtle rollback policy | Not justified initially |

**Delegated selection:** D5-08–10. Baseline import requires dedicated startup,
pre-execution, no-outstanding-work eligibility and host attestation. Reset
retains bytes and pending ownership. Failed import/replacement preserves the
prior usable owner. Reference host resolves saves or explicitly discards before
replacement/unload/destroy. Legacy void destroy is an explicit discard boundary,
never a claim of completion. New blank SRAM does not imply a committed file.

**Adversarial findings:** Dirty guest data, outstanding host work and an
affirmatively durable baseline are different facts. A clean-with-export case
must still respect host transaction barriers. Discard cannot cancel a rename
already performed. Failed candidate construction must not discard old work.

## Ordered host commits and recovery

| Option | Benefit / cost | Selected |
|---|---|---|
| Synchronous one-writer same-directory replacement | Small, ordered and fault-injectable; host may pause while saving | Yes |
| General async writer | Potential latency benefit; adds cancellation, fencing, lifetime and stale publication risks | Reopen only for measured consumer need |
| In-place overwrite | Less code but exposes partial authoritative data | No |
| Journal/database or multi-writer merge | Broader guarantees with much more machinery and scope | No |

**Delegated selection:** D5-11–15. Immutable export, exclusive temporary file,
complete write loop, tested file sync, checked close, atomic replacement,
required namespace sync, ACK last. Classify not-committed, committed and
uncertain outcomes. Block branch/slot/scope/teardown transitions while uncertain
work remains. Ignore orphan temps rather than promoting them. Distinguish
missing first save from corrupt existing data. Qualify only the actual Darwin
filesystem/stages exercised; other hosts and physical power loss stay unproven.

**Adversarial findings:** A rejected stale ACK does not undo an obsolete file
write landing last. Successful rename followed by failed directory sync can
leave the new target visible. Commit-before-crash-before-ACK can legitimately
produce a newer valid file. Fresh process ownership must not replay old tokens.
Atomic visibility and durable completion are separate properties.

Primary-source links, inspection date and transfer limits are in CONTEXT.md.
Linux documentation informed Linux syscall semantics; archived Apple manuals
and current Apple guidance did not qualify APFS or device power-loss behavior.
SQLite supplied ordering/failure-test lessons without its dependency/journal.
Open Group fetches returned 403 and a man7 fsync URL timed out for the
orchestrator; those failures are retained as limitations, not source evidence.

## Causal guest evidence and proportionate verification

| Option | Benefit / cost | Selected |
|---|---|---|
| Original MVS guest, same immutable media, distinct input-selected writes, real fresh reader | Proves persisted data is guest-consumed and distinguishes values | Yes |
| Host byte encode/decode equality | Cheap boundary check but insufficient causal persistence proof | Supplemental only |
| Snapshot-based reader continuation | Tests another capability and can mask absent durable import | No for SAVE-01 proof |
| Private game's invented save feature or recurring manual checks | No established feature; unnecessary private/human dependency | No |
| New framework/runner fleet | Broader coverage potential but duplicates existing infrastructure | No |

**Delegated selection:** D5-16–19. Reuse original GNMV emitters and existing
bounded process/CTest/Unity/CI patterns. Reader must consume before initialization
can mask missing bytes. No-import/wrong-value controls fail the named guest
output assertion. Keep write hooks, ownership/rejection, disk history and fault
stages independently observable. Real subprocess interruptions use stage
handshakes. Target zero human UAT, with source/input/build/platform identities
and per-invocation limits rather than lifetime run quotas.

**Adversarial findings:** Changing ROM bytes between writer/reader changes
media identity; select values with ordinary input instead. Nonzero video alone
does not establish guest reads. Mocked pre-operation failures miss post-rename
uncertainty. Timeouts/crashes are not successful negative-control detection.

## Combined adversarial disposition

The final synthesis makes six obligations explicit: dirty versus outstanding
work; startup eligibility independent of clean; exhaustion preserving guest
semantics; host-owned uncertainty surviving receipt supersession/discard;
scope uniqueness as an explicit trust contract; and void destruction as a
caller-directed loss boundary guarded by the reference host. The independent
review found no blocking contradiction once these were included. Implementation
validation remains future work; this conclusion is a discussion review only.

## Agent Discretion

Exact additive API names, record/token widths, envelope/slot field layout,
private module boundaries, platform sync calls, error precedence and measured
test limits remain delegated within D5-01–19. Reopen only from the concrete
evidence/consumer triggers in CONTEXT.md. Do not add another permission checkpoint
for routine choices or weaken acceptance to avoid a failed test.

## Deferred Ideas

Actual RetroArch policies remain Phase 06; packages/examples and AUD-02/03
remain Phase 07. Multi-writer, cloud, async framework, general migration,
memory-card, external-format and universal power-loss claims remain excluded.
No todo was folded or newly allocated. Discussion is complete; Phase 05 itself
is not implemented or accepted, and no plan has completed.

## Artifact checks and workflow result

A focused document check verified 19 ordered `D5-NN` decisions, all six context
sections, 35 existing canonical file references, no private absolute paths or
unexpanded template placeholders, and no PLAN files created. The independent
artifact reviewer returned clean. These are document checks, not runtime tests.

An attempted `gsd_run query validate.context 05 --ws=cpu-bus-diagnostic-sdk-alpha`
returned `unexpected positional argument "05"`. Inspection showed this command
checks context-window utilization, not phase CONTEXT documents; it was not used
as a phase-document pass. The focused structural/reference checks above are the
applicable evidence. Both discuss hook lists were empty. Session/focus and the
Phase 05 decision were recorded through registered workstream-scoped GSD state
handlers. Earlier Phase 05 context-absent routing prose is explicitly superseded
by that new state decision and current session/resume record.

Next named step: `$gsd-plan-phase 05 --ws cpu-bus-diagnostic-sdk-alpha`.
Pause after discussion; no implementation plan has completed and Phase 05 is
not complete.
