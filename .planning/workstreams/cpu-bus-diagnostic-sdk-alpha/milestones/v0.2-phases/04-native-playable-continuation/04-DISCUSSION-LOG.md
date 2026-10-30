# Phase 04: Native playable continuation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research or execution
> agents. Decisions are captured in `04-CONTEXT.md`; this log preserves the
> alternatives, research and recommendation synthesis.

**Date:** 2026-10-25
**Phase:** 04-native-playable-continuation
**Areas discussed:** Capture boundaries; integrator workflow; compatibility
policy; rejection diagnostics
**Implementation/evidence status:** Read-only code and primary-source research;
no emulator, fuzz, cross-build or frontend campaign ran during discussion.

## Selection and decision authority

The opening question offered four phase-specific areas:

1. Capture boundaries: completed native calls, including STOP and fault cases.
2. Integrator workflow: buffer sizing, capture/restore and compatibility facts.
3. Compatibility policy: initial build pairs and incompatible-state behavior.
4. Rejection diagnostics: actionable corrupt/mismatch/unsupported outcomes.

**User's choice:** All four. The user requested broad and deep relevant role
analysis, primary-source research where useful, viable alternatives,
patterns/antipatterns/footguns, an adversarial pass, and a coherent set of
recommendations to automatically follow. The user reiterated preference for
small, flat dependency trees and audited local/copied functionality where
appropriate. This explicitly delegates individual recommendation selection;
there was no need to repeat four questions per area or ask for approval of
each ordinary design choice. No unanswered question was defaulted silently.

## Independent perspectives and research limits

Three read-only `gsd-advisor-researcher` agents examined capture/complete state,
API/compatibility, and hostile import. The import reviewer performed an
additional adversarial pass over the combined policy and found no material
contradiction, while cautioning against a separate preflight object and
unnecessary embedding of unrelated compatibility IDs. The orchestrator
reconciled the findings with product usefulness, C/C++ ABI/ownership, timing,
2D video/audio, parser security, persistence ordering, test strength,
portability/build cost, privacy and maintenance/licensing.

The approved active requirements/roadmap and the two dated 2026-10-25 direction
reviews supplied the scope. Prior phase context supplied opaque instances,
transactional loading, explicit buffers, independence, proportional automated
evidence and truthful support claims. Historical snapshot deferrals are now
superseded only within the approved v0.2 scope. Shared PROJECT.md still contains
older next-milestone prose; the newer active workstream owns this milestone.
No shared project/configuration or frozen historical record was rewritten.

Primary sources and exact local references are recorded in CONTEXT.md. They
support implementation lessons, not new runtime qualification. MAME's old
state inventory is useful without adopting its global registration model;
zlib illustrates C buffer/error conventions without adding compression;
RFC 8949 supplies deterministic-encoding/security lessons without adopting
CBOR; LLVM supplies fuzz-harness guidance without requiring a new fuzz engine.

## Capture boundaries

| Option | Benefit | Cost / adversarial failure | Selected |
|--------|---------|----------------------------|----------|
| Healthy completed raw and frame calls, plus load/reset | Serves native cycle and frame users without altering guest time | Must preserve all in-progress secondary-device state | Yes |
| Frame-only capture | Simple frontend cadence | Excludes existing raw API consumers and still needs chip microstate | No |
| Run/tick to an aligned point before capture | Appears to reduce state complexity | Advances the guest, may emit output and changes the captured position | Rejected by existing acceptance contract |

**Recommendation adopted:** P04-C-01–04. A returned call is a quiescent host
boundary, not proof that the Z80 or YM2610 is idle. Preserve main-instruction
overshoot, frame carry, Z80 decoder state, YM wrapper deadlines and PCM filter
history. Preserve normal STOP with pending interrupt state. Reject faulted
capture based on result reason and machine latches, not status alone; raw MVS
execution can return `GN_STATUS_OK` with `GN_RUN_FAULT`.

**Recovery alternatives:** Requiring destruction/reload after every fault is
simpler but unnecessarily excludes useful recovery. Permit a fully staged,
validated known-good restore into a matching faulted loaded target when commit
safely replaces all affected guest state. Otherwise explicitly reject. Never
run/reset the target during validation; rejection preserves its fault state.

**Validation needs:** Inventory all fields and future-affecting counters;
exercise STOP/IRQ, raw overshoot, frame carry, nonzero secondary/audio phases,
read-only capture, repeated restore and real fresh processes. An incomplete
field inventory or failure to restore nontrivial chip state reopens the design,
not the requirement for exact playable continuation.

## Integrator workflow

| Option | Benefit | Cost / adversarial failure | Selected |
|--------|---------|----------------------------|----------|
| Caller-owned contiguous buffers | Matches existing API; avoids allocator ownership across shared-library boundaries | Must clearly separate capacity and actual payload length | Yes |
| Library-owned blob/release API | Hides sizing | Adds allocator/lifetime surface and leak opportunities | No |
| Stream callbacks | Reduces caller buffering for exceptionally large states | Adds partial I/O, callbacks and failure/reentrancy cases | Deferred unless measured need |

**Recommendation adopted:** P04-C-05–08. Provide a load-stable maximum and
actual capture length. Precheck insufficient capacity; emit deterministic bytes
only; retain no buffer pointer. Native import consumes one exact logical payload
and rejects arbitrary tails. Specify other error output behavior without an
unnecessary promise that every possible late capture failure preserves every
caller byte. The machine itself must remain unchanged by capture.

| Preflight option | Benefit | Cost / adversarial failure | Selected |
|------------------|---------|----------------------------|----------|
| Identity metadata plus structured restore diagnostics | One authoritative importer; actionable compatibility failures | No standalone file-inspection convenience | Yes initially |
| Lightweight envelope inspection | Convenient for a real offline tool/UI | Can be mistaken for full validity and adds surface before a consumer needs it | Deferred to concrete need |
| Reusable validated-state object | Could avoid repeated validation | New lifetime, stale bytes and time-of-check/time-of-use contract | No measured justification |

The review initially considered envelope inspection a reasonable small
convenience. The adversarial synthesis favors the smaller interface because
no actual current consumer requires it. If later justified, inspection must
reuse parser checks and restore must still validate everything. There is no
preflight token that authorizes skipping nested checks.

**Validation needs:** Query/capture do not advance time; exact/null/zero/short/
large/overlap cases; documented count/partial-output behavior; no host padding
leaks. Capture/restore cannot make unreadable arbitrary C pointers safe.

## Compatibility policy

| Option | Benefit | Cost / adversarial failure | Selected |
|--------|---------|----------------------------|----------|
| Independent format/replay/save/ABI contracts; canonical effective media identity | Models actual compatibility instead of incidental packaging | Requires maintained IDs and evidence | Yes |
| Exact source/build SHA import gate | Easy provenance restriction | Rejects equivalent builds; identical SHA still cannot prove complete state | No default gate |
| Automatic old-state migrations or universal interchange | Broad convenience | New compatibility maintenance without current consumer evidence | Out of scope |

**Recommendation adopted:** P04-C-09–13. Keep byte schema, guest behavior,
durable medium/format and C ABI distinct; no need to embed all four in every
snapshot. The importer checks the identities that affect restoration. Build
metadata remains provenance. Behavioral fixes must trigger replay-identity
review even when schema does not change.

Media identity uses role-labelled, length-delimited normalized immutable bytes
and effective interpretation. Equivalent container order or transforms that
produce identical loaded content should match. Optional audio BIOS, changed
region bytes, mapped extent or effective profile/configuration must matter.
Prefer an audited small SHA-256 primitive over test-only FNV or a crypto
framework. Hashes are neither signatures nor redistribution permission.

| Initial exchange evidence | Benefit | Cost / limit | Selected |
|---------------------------|---------|--------------|----------|
| Same-build fresh processes only | Cheapest process-independence proof | Does not exercise a different build configuration | Baseline, then extend |
| One bidirectional existing Debug/Release pair on development host | Useful independent build/optimization seam without a new fleet | No cross-OS/architecture/compiler claim | Yes |
| One cross-OS pair through existing CI | Adds another tested portability seam | Requires artifact handoff and exact consumer coordination | Optional later evidence |
| Every ordered platform/compiler pair | Broad matrix | Cost and maintenance exceed current demonstrated need | No |

The API reviewer proposed an existing cross-OS CI pair as a useful possible
first extension. The synthesis starts with available Debug/Release builds to
avoid making hosted orchestration a prerequisite for the native result.
Nothing may label an untested pair supported. The public fixture carries
exchange evidence; the commercial scene remains local. Actual package support
is still Phase 07's obligation.

## Rejection diagnostics and hostile import

| Option | Benefit | Cost / adversarial failure | Selected |
|--------|---------|----------------------------|----------|
| Fixed reasons/detail plus bounded layered validation and staged commit | Actionable machine errors and atomic live-state protection | Requires nested semantics, bounded memory and infallible commit | Yes |
| Generic status with shallow envelope check | Minimal surface | Misses dangerous nested state and obscures recovery | No |
| Verbose free-form errors and live mutation/rollback | Appears easy to debug | Unstable text ABI, potential data disclosure, incomplete rollback | No |
| Whole-image staged swap/free | Reuses media-load strategy | Frees backup RAM and can invalidate retained pointers/callback userdata | Not unchanged |

**Recommendation adopted:** P04-C-14–18. Return stable categories and optional
bounded section/field/offset details; safe static text is convenience only.
Do not echo supplied bytes or use a mutable global last-error buffer. Validate
trusted size limits and overflow-safe structure before nested codecs, then
all required semantics before staging commit. Reject missing/duplicate/unknown
required sections, unsupported identities and noncanonical encodings.

**Concrete findings:** `z80_candidate_restore` checks version/pins and then
copies decoder state; it is not a safe public importer. `ymfm_saved_state`
returns zero after reader exhaustion and casts state enums; a correctly sized
outer envelope cannot make its content safe. The wrapper separately owns
timers/busy/clock state. Outer test-allocator injection does not automatically
cover chip `calloc`, C++ `new` or vector allocation. All need proportionate
validation/failure evidence.

Stage private state and all fallible allocations before a commit with no
fallible work. Do not call live/host output callbacks while staging. Retain
backup-RAM backing storage across success; retain all relevant state, ownership
and addresses across rejection. Persistence ownership is outside guest state;
Phase 05, not this discussion, implements/proves native ACK lineage.

**Validation needs:** P04-C-19–20 bind meaningful omissions and nested invalid
values to observable failures, not merely failed return codes. Rejection tests
compare future guest effects/video/exact PCM/time to an independent witness
and check pointer/ownership retention. Reuse current mutation/minimization
tools, synthetic public seeds and bounded sanitizer-supported runs. Preserve
failed results. Do not require recurring manual gameplay for machine criteria.

## Confidence, alternatives and reopening

Confidence is high in the chosen behavioral contract and medium in complete
chip validation/staging cost. No runtime tests ran. The decisive risks are
future-affecting state omission, unsafe nested import, fault recovery that
cannot commit atomically, and retained-memory invalidation. Investigate those
early in the research/planning step. Reopen a material architecture/scope
decision if evidence defeats the chosen approach; do not substitute weaker
continuation or silently accept unverified payloads.

## Agent discretion

Exact additive names/types/error record, canonical byte order and field layout,
small hash source/provenance, state staging/cache reconstruction and measured
test/resource bounds. No new dependency or public allocator/stream contract
without demonstrated need. User delegation resolves routine choices; the next
named GSD step still requires the user's continuation/model checkpoint.

## Deferred Ideas

Existing Phase 05 save/ACK/writer work; Phase 06 actual RetroArch/pointer/SRAM
policies; Phase 07 examples/package delivery and AUD-02/03; future streaming,
migrations, broad exchange matrices, compression, rewind/netplay and new
hardware/game scope. No new phase requirement or matched pending todo was added.

## Documentation verification

The first canonical-reference check caught an incorrect doubled directory in
the vendored Z80 path. It was corrected to `third_party/chips/z80.h` before
rerunning the checks. This was a documentation finding, not a runtime result.

## Planning parser normalization — 2026-10-25

The installed OpenGSD 1.18.0 decision coverage gate returned `could-not-parse`
for the original P04-C identifiers. Planning added D4-NN aliases to the same
context decisions and their existing plan citations. Original P04-C-NN IDs
and approved wording remain intact; no scope or acceptance decision changed.
The failure is retained in the planning check record. This is a current-runtime
format repair, not a disabled gate or coverage override.
