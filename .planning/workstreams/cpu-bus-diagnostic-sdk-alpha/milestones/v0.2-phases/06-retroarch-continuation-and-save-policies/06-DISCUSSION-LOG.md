# Phase 06: RetroArch continuation and save policies - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution
> agents. Decisions are captured in CONTEXT.md; this preserves alternatives.

**Date:** 2026-10-27
**Phase:** 06-retroarch-continuation-and-save-policies
**Areas discussed:** Native state through libretro; stable conventional SAVE_RAM;
historical/current-SRAM policy; actual frontend evidence and convergence.

## User direction and decision authority

The user invoked `$gsd-discuss-phase 06 --ws cpu-bus-diagnostic-sdk-alpha`,
provided the Phase 05 closeout at `08c21092`, expressed concern about another
loop, and requested broad/deep relevant-role analysis, primary-source research,
adversarial synthesis and automatic adoption of coherent recommendations. Their
dependency preference remains smaller, flatter trees, with small owned/audited
copies preferred when understandable. The generic role list was adapted to C
emulation/frontend integration; unrelated web/3D frameworks were not imported.

All four areas were selected by that instruction. No interactive choice was
fabricated: the alternatives below were considered by the agents and selected
under delegated authority. No `--auto`/chain configuration was enabled, and no
planning or execution step started. Existing unrelated workspace edits remain
outside this step. No actual emulator/frontend campaign ran here.

## Native state through libretro — D6-01–04

| Option | Benefit | Cost or failure mode | Selected |
| --- | --- | --- | --- |
| Direct GNST with exact per-load capacity | One codec/identity authority; fits accepted native API and pinned frontend | Adapter must retain its size even after guest faults | Yes |
| Adapter envelope with padding | Could hold future adapter-only state | Redundant parser/version/length rules without a present need | No |
| Compile-time maximum for every content | Simple frontend allocation shape | One fixture measurement is not a universal bound; introduces padding rules | No |
| Looser trailing-byte import | Might accommodate unspecified frontend padding | Weakens exact native parsing; pinned frontend passes exact core length | No |

**Delegated choice:** direct native bytes, stable exact size for admitted loaded
content, healthy pre-run/completed-call capture, native atomic restore and no
guest/input/output side effects. Serialize accepts excess capacity without
making it logical payload; unserialize requires exact logical length.

**Relevant lenses:** integrator usability, C ownership/ABI, parser security,
emulator determinism, video/audio continuity, compatibility and maintenance.
The strongest alternative is an adapter envelope if a concrete adapter-owned
state field later appears. None is established now. Native diagnostic codecs
and the older GNFX public-fixture frontend are distinct paths; the original MVS
GNMV/save fixture is the public playable state/SRAM witness. Do not silently
extend native schema scope merely to remove GNFX's unsupported result.

**Evidence:** vendored header and notice at
`2b96a82bd8479bb3547d271e1eefadc82dd2161e`; current native contract/implementation;
pinned RetroArch `tasks/task_save.c` lines 397–407 and 789–798 retain and pass
unaligned exact core lengths. Source confidence is high; actual-binary acceptance
remains future work. A changed native payload shape or actual frontend size
incompatibility reopens the affected bridge, not accepted unrelated campaigns.

## Stable conventional SAVE_RAM — D6-05–06

| Option | Benefit | Cost or failure mode | Selected |
| --- | --- | --- | --- |
| Private view of existing in-place SRAM | Stable address; immediate guest/frontend visibility; no extra copy owner | Requires explicit retention/teardown and access ordering | Yes |
| Adapter-owned mirror | Can isolate an adapter buffer's lifetime | Bidirectional coherence around raw writes, capture and restore can lose data | Only if a demonstrated need defeats the simpler view |
| Native export/import/ACK as the raw frontend path | Reuses named native operations superficially | GNSV is a different format; frontend cannot truthfully provide native ACK | No |
| New public mutable native-memory API | Could serve another host later | Widens ownership/mutation contract without a scoped consumer need | No |

**Delegated choice:** expose only existing 65,536-byte MVS SRAM through a private
stable view; null/zero elsewhere. Direct frontend copies must affect guest reads
and future snapshots. Native receipt/durability safety is not attributed to the
raw frontend path; no second host writer runs beside RetroArch.

**Relevant lenses:** memory safety, native API ownership, frontend lifecycle,
threading, persistence, simplicity and long-term maintenance. A context API or
stable address alone proves neither coherence nor race freedom. The current
native retained backing is reusable, but no production raw accessor exists;
test-only address getters are not the implementation seam.

**Adversarial examples:** frontend holds the original pointer while restore
swaps/frees it; external B never reaches guest reads because a mirror imports A
later; a UI success message is interpreted as durable ACK. The chosen ownership
boundary and pointer/guest-effect checks must reject these false conclusions.

## Historical/current-SRAM policy — D6-07–09

| Option | Benefit | Cost or failure mode | Selected |
| --- | --- | --- | --- |
| `block_sram_overwrite=false` | Complete historical guest restoration and exact-continuation baseline | Can intentionally rewind newer guest SRAM and later publish that history | Baseline |
| `block_sram_overwrite=true` | Keeps current SRAM during normal load/undo | Hybrid machine; preservation depends on upstream allocations | Separately named/tested mode |
| Core duplicates/overrides the frontend option | Could enforce another policy | Competing authorities and least-surprise failure; native state would stop being complete | No |
| State/load/undo with periodic autosave off; periodic save/restart separately | Uses explicit supportable operations on the existing pin | Does not qualify simultaneous threaded autosave plus restore | Yes |
| Run threaded autosave and restore together until a GUI run passes | Looks representative | A nondeterministic passing run cannot prove absent synchronization | No |
| Patch or upgrade frontend during this discussion | Could address an upstream gap | New pin/build/ownership work without a demonstrated combined-operation requirement | Not allocated |

**Delegated choice:** both SRAM modes, explicit settings, A/B guest-causal load
and undo-load evidence, followed by separate disk/writeback/restart observations.
Undo-save affects a state file; undo-load affects machine state. No conventional
frontend mode inherits native ACK, strict GNSV validation or crash-atomic claims.

**Relevant lenses:** player expectations, preservation of progress, exact
emulation, host concurrency, parser limits, product documentation and evidence
honesty. A cannot simultaneously remain historical and become current B; the
two policies cannot promise the same continuation.

**Synchronization source finding:** at RetroArch
`69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576`, `save.c` retains the raw pointer and
locks its compare/copy worker; `runloop.c` locks around `core_run`, while
`core_unserialize` directly calls the core without that lock. The main loop
checks task callbacks after iteration, and load/undo paths perform deserialize
and SRAM copies without the autosave lock. The wrapper and command dispatch
were inspected too; absence of a lock in `task_save.c` alone was not accepted
as sufficient analysis. This establishes a source-level overlap risk, not a
measured runtime failure or a new original-hardware claim.

The selected state configuration pins `autosave_interval=0`, with normal SRAM
load/exit-save enabled. A separate nonzero-interval route exercises periodic
writeback during ordinary locked execution and fresh restart, with no restore,
undo or arbitrary external writes racing that worker. Pointer lifetime across
restore remains required. Neither route claims overlapping threaded-autosave
safety. If the approved acceptance requires simultaneous operations, that
specific frontend decision remains open; separate passes cannot satisfy it.
Changing pins or claiming a new frontend synchronization guarantee requires
new evidence. A clean run cannot close this source-level concern.

## Actual frontend evidence and convergence — D6-10–16

| Option | Benefit | Cost or failure mode | Selected |
| --- | --- | --- | --- |
| Adapter seams plus actual RetroArch transactions and fresh native witnesses | Covers API safety and real frontend policy, with causal comparisons | Must align actual input/frame boundaries and prove observer transparency | Yes |
| Callback harness only | Fast deterministic regressions | Does not exercise real frontend container, restart, autosave or undo | Seam coverage only |
| Screenshots/UI success/state file only | Useful smoke observations | Can pass with swallowed load, cached output, or no guest consumption | Smoke only |
| Rebuild every native campaign and add a general controller/framework | Broad-looking machinery | Duplicates accepted scope and encourages unbounded audit loops | No |

**Delegated choice:** reuse existing tools and original guests. Actual frontend
save/load/undo must be independently observable. Use its actual saved MEM
payload in a fresh native witness and compare subsequent meaningful guest/raw
frame/core-PCM/time effects with the same sampled inputs. Extend existing
opt-in observations only where necessary; record any forwarding/instrumented
core identity and keep a production-core smoke. Validate a WAV tap against
known/native PCM plus a negative control before treating it as exact core PCM.

Existing actual smoke uses `--sram-mode=noload-nosave`, so it cannot qualify
FRONT-02. Existing raw callback replay starts from fresh load; it does not prove
actual frontend restore. The current input observer covers sequence/timing and
audio counts, with raw video and restore events still missing. These are bounded
integration gaps rather than reasons to build another harness ecosystem.

**Relevant lenses:** independent QA/oracles, native/video/audio boundaries,
asynchronous frontend task behavior, CI cost, maintainer usability, licensing,
private-data protection and release claims. Raw core emissions differ from
already displayed frames or queued sound; a frontend file differs from its
native payload. Public original fixtures prove this emulator's behavior, not
silicon truth. Private MVS continuation stays local and need not prove an
invented game save feature.

**Adversarial controls:** no/wrong save and guest reads before initialization;
distinct A/B values; wrong SRAM policy; swallowed restore; omission of meaningful
future state; raw-output transformation; retained pointer invalidation; atomic
rejection with future execution; periodic save observed before exit. A timeout
or crash is not the expected causal failure.

**Convergence:** map FRONT-01–03 and the four existing success criteria to
automated current-revision evidence and the installed required acceptance/review
gates. Explicitly type machine-checkable plan prohibitions as test-tier only
when named enforcement is wired. Zero artificial human UAT or recurring manual
labeling. Preserve failures and unknowns. Reopen only relevant source/input/
environment/criteria changes or regressions; administrative handoff edits do
not start another campaign. Repair/review coherent in-scope faults during the
authorized step; change hypothesis or use GSD debug escalation after repeated
failed repairs. Do not create unchanged gap plans from stale report status.

## Independent review record and confidence

- `state_adapter_advice` (typed `gsd-advisor-researcher`): state/API/size and
  retained-buffer tradeoffs; direct GNST recommended.
- `frontend_save_policy_advice` (same role): pinned save/load/undo/config source,
  raw interface limits and explicit autosave call-chain follow-up.
- `frontend_evidence_advice` (same role): actual app versus harness evidence,
  observer gaps, guest-causal restart and loop prevention.

The orchestrator challenged exact versus padded sizes, GNFX versus original MVS
fixture scope, source-lock inference, transparent observation, replay position,
and supported operation combinations, then reconciled recommendations into one
context. Context7 was unavailable; pinned source, the vendored header and current
local implementation supplied the relevant contracts. The raw-header web fetch
and one `core.c` lookup failed; no conclusion depends on those failures. The
wrapper was found in `runloop.c`. No copied third-party code or dependency was
added, and other projects remained read-only.

Confidence is high for pinned API/source observations and scope separation,
medium for the as-yet-unexecuted actual-binary evidence path. This discussion
claims no new runtime pass, no safe autosave/restore overlap, and no phase
acceptance. Technical mechanics and measured bounds belong to planning and
execution; no unresolved user preference requires another interview.

## Agent discretion

Private names/layouts, capacity-cache placement, narrow observer/helper changes,
fixture cases, asynchronous completion handshakes and measured per-invocation
bounds within D6-01–16. No global serializer/controller framework, new dependency,
scope expansion or silent acceptance relaxation is authorized by that discretion.

## Deferred ideas

Phase 07 owns AUD-02/03, the known release-wide rights inventory reconciliation,
installed examples and delivery. The historical 105/106 and targeted 2/2 repair
remain preserved. New frontend pins/patches for concurrent autosave/restore,
general migrations, memory cards, native mutable-memory APIs, device-queue
rollback, broader platforms and universal durability are not allocated here.

No pending todo matched Phase 06. No pre-existing Phase 06 context, SPEC, plans
or interrupted discussion checkpoint existed at initialization. Named workflow
pauses remain intact; next is planning only after user continuation.
