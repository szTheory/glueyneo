# Playable continuation and durable saves: upstream direction

Reviewed 2026-10-25 against local implementation `f33227d351cb2b2b9ecdee4a2f97ad9299659682`.
This is dated source research and scope guidance, not an implementation,
qualification receipt, API design or execution plan. Active workstream
requirements and roadmap own subsequently allocated scope. No emulator,
frontend, sanitizer or disk-fault campaign ran during this review.

## User direction and workflow boundary

During `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`, the user chose
continuation/persistence plus AUD-02/03 repairs, then chose the existing bounded
playable machine, native API and RetroArch over a diagnostic-only deliverable.
The user subsequently requested upstream breadth/depth, independent technical
perspectives, primary-source research, adversarial review and coherent
recommendations to follow. Apply those recommendations within initialization;
retain the installed requirements and roadmap checkpoints and the pause before
phase discussion/planning/execution. Do not prescribe function signatures,
wire layouts, phase plans, or speculative frameworks here.

Recommended planning identity: **v0.2 — Playable continuation and durable saves**.
The planning milestone follows v0.1; it does not choose the next public package
version or equate itself with published SDK v0.2.1. Continue this workstream's
phase numbering after 03; separate archived First Playable Game phases do not
become active phases here.

## Goal and concrete consumer result

A native integrator and a user of the pinned RetroArch configuration can resume
the existing supported playable machine from a saved state. The resumed core
emits the same guest effects, video, PCM and deterministic timing for the same
future inputs. A host can separately retain the modeled MVS backup RAM across
processes, and a guest demonstrably consumes prior writes. Original public
fixtures establish reusable evidence; the existing selected MVS scene extends
coverage locally without publishing media, game-derived states or captures.

MVS backup RAM is the already modeled storage at issue. This does not add
memory cards, promise that the selected commercial scene offers a game-save
feature, or equate backup RAM with a resumable game position. Snapshots provide
the position-resume behavior.

## Decision synthesis

| Decision / perspectives | Recommendation and rationale | Strongest alternative, cost and reopening evidence |
|---|---|---|
| Product and native/frontend consumers | Qualify existing diagnostic/public-fixture paths and the already bounded playable machine. Prove native and actual RetroArch consumers. Keep unsupported profiles explicit. | Native-only is cheaper but misses the user's selected consumer. Wider game/BIOS/AES coverage needs separate evidence and scope. |
| Hardware state, CPU, 2D video and audio | Complete future-affecting state at supported completed-call boundaries, including pending events, rational clock carry, secondary CPU microstate and PCM filter history. Reconstruct host bindings and safely derived caches. | CPU registers/RAM or register replay alone omit phases and pending events. Narrow boundaries further only when executable evidence proves a meaningful reduction in risk without excluding the chosen consumer. |
| Security and public parser | Treat all imported bytes as hostile, including nested chip payloads. Bound work and resources, validate structure and semantic invariants, and reject invalid imports without changing live continuation or persistence ownership. | A checksum or same-sized dependency blob does not establish semantic safety. A staged object alone also cannot make an unsafe parser safe. |
| Compatibility and C ABI | Canonical explicit-byte-order encoding; separately identify snapshot format, replay behavior, durable-save medium/format and public ABI. Bind snapshots to media, machine profile/configuration and dependency-state ancestry. Qualify exchange only across configurations actually tested. | Raw struct dumps are small to implement but encode padding/pointers/compiler layout. Permanent migrations and every cross-platform combination would expand the milestone substantially. |
| Save-state UX and determinism | Default full-state restoration rewinds guest backup RAM with the rest of the machine. Persistence epochs, acknowledgments, outstanding I/O and host ownership never rewind with it. A restore is not a disk commit and must not inherit an old clean acknowledgment. | Preserving current guest SRAM produces a mixed-time machine. It can be useful as an explicit frontend option, but cannot carry the exact historical-continuation claim. |
| Persistence and distributed-systems lessons | One ordered writer per authoritative save slot; the smallest reference consumer may be synchronous. Stale/duplicate/reordered/foreign ACKs cannot mark new dirty work clean. Pending writes must be resolved before changing branch or slot. | Generation checks alone cannot prevent an older asynchronous file write from landing last. Multi-process merging, cloud sync, a save database and general conflict resolution are deferred. |
| Lifecycle and host ownership | Reset retains modeled NVRAM. Failed import/media replacement leaves the prior machine usable. Before successful replacement/unload/destruction the host must finish saving or deliberately discard pending data. Core destruction performs no hidden I/O. | Destructor flush cannot report failures reliably and violates the native core boundary. A host can choose a different documented discard policy without inventing durable completion. |
| RetroArch integration | Preserve the frontend-visible SAVE_RAM address for the frontend's retention period across successful/rejected state loads. Qualify conventional frontend loading/autosave/restart and named SRAM-overwrite settings separately from native ACK behavior. Prefer a fixed content-bound serialization size. | Naive shadow-image swap/free can leave autosave with a dangling pointer. The frontend's raw memory interface does not supply native export/ACK semantics or strict malformed-save-file rejection. |
| Durability and portability | Require a complete host write/reopen path with guest consumption and controlled write/flush/replace/interruption failures. Name tested OS/filesystem assumptions and remaining loss window. Host I/O stays outside the core. | Exported bytes alone are not end-to-end persistence. Atomic replacement and power-loss durability differ; do not promise all-device power-loss survival from process-interruption tests. |
| Dependencies and maintenance | Keep owned runtime/bookkeeping in C17 and reuse the current pinned chips through their private interfaces where safe. Audit small necessary adapter/validation changes. No new serializer, compression or persistence dependency is justified now. | Rewriting YM2610 in C is a separate correctness project. A dependency may be reconsidered only for a demonstrated correctness/maintenance gap, including its transitive and licensing costs. |
| Delivery, licensing and operations | Qualify the actual new source/package and intended consumers, preserve existing release safeguards and imported notices, and keep private media/state/captures local. Fix AUD-02/03 with focused regressions in the existing tooling. | Old diagnostic release checks and archived gameplay receipts do not qualify new state behavior. Do not republish private local history or turn two repairs into a new evidence/release framework. |

## Source findings that materially affect scope

- [Board state](../../src/instance.c) owns protection/bank state, VRAM access
  state, IRQ/frame/animation/watchdog/calendar state and sound, beyond CPU/RAM.
  [Native sound](../../src/sdk_private.h) also owns clock remainder, PCM output
  phase and filter history alongside borrowed pointers and active output sinks.
  Classify fields by their effect on future behavior: even a diagnostic counter
  belongs in the contract if its overflow changes execution.
- The [private CPU record](../../experiments/owned_cpu/cpu.h) is explicitly a
  same-build internal contract. The [Z80 restore helper](../../src/chips/z80_candidate.c)
  copies decoder state after limited internal checks. Neither helper is an
  already qualified public byte importer.
- Pinned ymfm revision `81aec25ccbb98f4873a255f7551ac4dadac59b4a`, plus the
  documented local reset patch, supplies a chip state traversal. Its
  [byte reader](../../third_party/ymfm/src/ymfm.h) silently returns zero after
  exhaustion; exact length checks and semantic validation must precede any
  exposed import. [Glueyneo's wrapper](../../src/chips/ym2610_candidate.cpp)
  separately owns busy/timer deadlines and sample-clock remainder. The
  [dependency notice](../../third_party/ymfm/NOTICE.md) preserves ancestry and
  current limits. Reusing the chip traversal does not capture the whole board.
- [Frontend research](2026-10-25-continuation-frontend-research.md) inspects
  pinned libretro header `2b96a82bd8479bb3547d271e1eefadc82dd2161e` and RetroArch
  v1.22.2 commit `69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576`. In that frontend,
  autosave retains the SAVE_RAM pointer, and SRAM preservation can restore
  current SRAM after state loading. These constrain pointer lifetime and claims.
- [AUD-02/03 dispositions](../workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-CLOSEOUT.md#debt-disposition)
  are null-row error classification and instrumented static-package linking.
  [CMake 3.20 usage requirements](https://cmake.org/cmake/help/v3.20/command/target_link_options.html)
  distinguish private link options from transitive interface requirements.
  [Clang ASan documentation](https://clang.llvm.org/docs/AddressSanitizer.html)
  requires the sanitizer runtime at final executable link. Support an installed
  instrumented static consumer on explicitly supported toolchains without
  imposing sanitizer flags on ordinary packages. No CMake minimum increase is
  justified by this repair. These are build-contract facts, not a repair test.

## Adversarial evidence to require downstream

Use uninterrupted execution as the continuation baseline, then capture and
restore into a separately allocated instance and a fresh process with identical
immutable media and future inputs. Compare guest effects, deterministic time,
raw pixels and exact PCM over meaningful windows. Include nonzero phases,
pending IRQ/timer activity, banked sound, repeated restore and distinguishable
instances. Deliberately omit/reset meaningful state to prove the test detects
it; encode/decode/encode equality alone can hide symmetrical omissions.

Exercise malformed/truncated/oversized/incompatible/foreign-media payloads and
allocation failures, including nested chip state. Verify the rejected import
does not change subsequent live output, dirty ownership, or retained memory
addresses. Use proportionate mutation/fuzz regressions at this new hostile
boundary, rather than exhaustive enumeration or a new qualification framework.

For durable saves, an original guest writes distinct values, the host commits,
a genuinely fresh process reopens, and guest execution reads the values and
changes observed output. Add write-after-export, old-state-after-new-save,
ACK-after-restore/reload, duplicate/foreign ACK, reset and teardown cases. Test
writer ordering and controlled commit failures separately from native ACKs.
The selected private scene need not invent a save feature to satisfy this.

RetroArch evidence must exercise actual state save/load, restart-save loading,
buffer lifetime and the named SRAM policies; a callback harness does not
substitute for the actual frontend. Exact native output does not rewind samples
already queued on a host audio device or frames already displayed. Deterministic
continuation proves restoration of this emulator's behavior, not silicon truth.

## Host-platform primary sources and transfer limits

Inspected 2026-10-25. These explain why host durability needs its own tests;
they do not qualify any current Glueyneo host writer.

- [Linux fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html): syncing a
  file does not itself guarantee the containing directory entry is persisted.
- [Apple archived fsync(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html):
  distinguishes ordinary syncing from the stronger drive-flush request. This
  historical guidance is not current APFS/device power-loss evidence.
- [Microsoft FlushFileBuffers](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers)
  and [ReplaceFileW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-replacefilew):
  flushing and replacement are separate operations; the documented replacement
  write-through flag is unsupported. Qualify the actual platform path.
- [SQLite atomic commit](https://www.sqlite.org/atomiccommit.html): demonstrates
  the importance of write ordering, flushing and filesystem assumptions in a
  real persistence system. Transfer that reasoning, not its database/journal
  architecture or its durability claims, to this small fixed-medium host path.

## Review coverage, confidence and limits

Three independent perspectives examined frontend contracts, complete machine
state, and persistence/lifecycle failure modes. The orchestrator reconciled
their recommendations with C ABI/portability, dependency, testing, product and
delivery constraints. No generic UI, 3D, web framework or unrelated language
investigation was needed for this C/core and libretro scope.

Confidence is high in the separation of guest state, host persistence ownership
and frontend policy; medium in implementation cost until nontrivial chip/audio
restoration runs. A failure to restore complete chip state safely, unstable
frontend buffer ownership, or a requirement for universal disk rollback
protection would change the recommendation and must be surfaced in downstream
discussion. Preserve unknown hardware and power-loss outcomes. Do not add a
fallback that weakens the selected playable-continuation goal just to pass.

Open repository triage found no open issues and one old PR, #2,
`test(05-06): bind hosted MVS qualification receipt`, last updated 2026-10-09.
Its broad older gameplay/planning diff is not a clean continuation baseline;
no merge or change was made. Reconcile it in shipping against intended public
source rather than automatically carrying it into this milestone.

The primary-source review here supplies the upstream research needed to scope
requirements. Recommend skipping a second generic ecosystem fan-out in this
initialization, preserving historical `.planning/research/` unchanged, and
performing focused remaining research during the installed phase workflows.
