# Product roadmap — Glueyneo

**Updated:** 2026-11-09 during Phase 09 Wave 5 execution.
**Authority:** This file owns rolling product direction for this workstream.
[ROADMAP.md](ROADMAP.md) owns execution phases; [REQUIREMENTS.md](REQUIREMENTS.md)
owns the approved current deliverable. Planning milestones are not package
versions. The user approved all 12 requirements on 2026-10-30; the three-phase
execution roadmap was separately approved on the same date.

## Refresh rule

At every milestone start and close, reconcile shipped/partial work and accepted
debt, recommend the next useful deliverable with its strongest alternative,
retain the evidence and reason for the ranking, and promote only approved scope.
Reorder when a concrete player failure or host need changes value. Snapshot the
directional document with milestone archives. Future horizons have fewer
details than the current deliverable and carry no fixed date/version promise.

## Completed baseline

v0.1 delivered the diagnostic SDK; the separate First Playable Game workstream
accepted the bounded Metal Slug X scene; v0.2 accepted native continuation,
durable MVS SRAM, pinned RetroArch progress policies and source-bound delivery.
Those identities/limitations remain in the [ledger](MILESTONES.md), archives and
[current state](STATE.md). Public SDK v0.2.3 is a real release containing a
libretro core, but ordinary game ZIP loading remains absent. Do not infer the
new milestone's compatibility from that release or rebuild completed state work.

## Immediate — ordinary ZIP play and useful delivery

**Owner-selected direction, 2026-10-30:** make the existing RetroArch setup useful
for personal gaming ASAP. The failed Last Blade 2 ZIP attempt makes ordinary
ZIP/BIOS loading the first priority. Keep Metal Slug X as the existing anchor,
and Last Blade 2 as the explicit new standard-board target.

Approved delivery sequence, Phases 08–10:

1. **ZIP/BIOS first play.** Shared bounded normalization at the host/tool seam,
   whole-archive RetroArch loading, validated firmware discovery, useful errors,
   the current supported game's normal ZIP route, and short install/control docs.
   Make a useful optimized core available early and exercise the existing
   release pathway at a qualifying shipping boundary. No manual conversion as
   the ordinary player's happy path.
2. **Last Blade 2 and safe progress.** A genuine ordinary-board profile,
   adequate bounded region capacities, required runtime repairs, real match
   controls/picture/sound and supported fresh-process state continuation.
   Fix concrete first faults and add regressions. Missing supplied firmware
   remains a prerequisite; do not silently replace the chosen title or media.
3. **Downloaded player delivery and libfuturo provider handoff.** Complete the
   source-to-release-to-install-to-play consumer proof and core metadata/docs,
   preserving the existing release controls. Finish a narrow source-linked
   handoff for the consumer. Documentation and useful incremental artifacts
   already accompany earlier slices; this is not a reason to delay first play.

No implementation is claimed. P1 is the current gaming scope; a two-player
requirement would be an explicit addition. Exact set/layout/checkpoint and
memory budgets belong to discussion/design after these requirements are agreed.

## Next preferred — actual libfuturo play

Implement and prove a libfuturo-owned consumer using supported content and
exact source/artifact/config identities: library action → load → working
controls/picture/sound → declared progress handling → orderly library return.
libfuturo links cores in-process through a static adapter with no plugin ABI;
its `lf_load` takes one in-memory content span and has no BIOS slot, so Neo Geo
support also needs libfuturo-side contract extensions (BIOS plus ROM
regions/archives, input ports, master-clock cadence, save topology). libretro
remains the working near-term path. Playstead remains a longer-term consumer
target.

**Promotion trigger:** ordinary RetroArch play is useful, provider artifacts
and policies are available, and the consumer project is explicitly scoped.
A handoff, fixture harness or direct RetroArch run does not satisfy libfuturo
acceptance. Exact Continue/history requires its own host capture/load and durable
progress policy; recent-play UI alone establishes none of that.

**Strongest alternative:** first repair a reproduced title blocker or host
pacing problem that prevents ordinary gaming. Re-rank from the actual failure,
not an assumed feature checklist.

## Mid-term — more games and measured accuracy

Broaden cartridge/protection/BIOS/input/raster/audio coverage from the owner's
actually played titles and primary-source evidence. Add P2, alternate BIOS/AES,
memory cards or another actual frontend platform when user need warrants it.
Keep exact profiles, meaningful progress and unknown outcomes visible instead
of manufacturing a whole-library percentage.

The C-first language preference remains in force, with this one isolated C++14
`ymfm` YM2610 sound dependency accepted behind its private C interface. The
user considers C++ compiler support broadly mature and expects a port could be
substantial, so this is a long-term option rather than an active concern. Avoid
spreading C++ through owned runtime code. If a concrete portability problem
arises, consider a gradual strangler-style C replacement and re-prove its
behavior; see [backlog Phase 999.1](phases/999.1-long-term-c-path-for-ym2610-sound-dependency/).

Profile representative quiet/loaded native and frontend workloads if stutter,
underruns or resource pressure recur. The
[host-contention seed](../../seeds/SEED-261024-kuv-host-pacing-qos-and-contention.md)
retains an unconfirmed hypothesis and comparison plan. Guest slowdown,
execution cost and host scheduling/pacing are separate; optimization does not
silently alter hardware time.

## Longer horizon — a smoother shared-host experience

Compare Playstead in-process libretro hosting, native C integration or a helper
only when a one-app play/Continue requirement, crash-isolation need or measured
external-host friction justifies the extra device/lifecycle/IPC obligations.
No general emulator framework is presumed. Broader platforms, efficiency,
inspection tools, browser/AI/TAS and cross-device progress follow demonstrated
needs rather than delaying the immediate gaming path.

## Decision provenance

| Date | Direction | Reason / confidence |
|---|---|---|
| 2026-10-30 | Scope ZIP/BIOS personal gaming before Playstead, using Last Blade 2 explicitly | Direct owner prioritization after failed ordinary ZIP loading; high confidence in value, gameplay feasibility still unproven. |
| 2026-10-30 | Ship useful player slices through existing machinery | Public v0.2.3 CI/CD and download exist; remaining work is user-facing loading/install/actual-host proof, not a new release framework. |
| 2026-10-30 | Retain separate provider/consumer boundaries and trigger-based horizons | Source inspection and Muhtari lessons support ownership separation; current Playstead source is mutable and unqualified for Neo Geo. |
| 2026-11-09 | Keep C the default and defer any `ymfm` C port | The user prefers straight C, considers C++ compiler support broadly mature, and accepts this isolated best-in-class sound dependency behind a private C interface. Porting may be substantial; revisit a gradual strangler-style C replacement only if a concrete portability problem appears. Backlog Phase 999.1 captures the option. |
| 2026-12-11 | Retarget the Phase 10 consumer handoff from Playstead to libfuturo | The user reports Playstead is not ready yet; libfuturo is the near-term embedding target, with libretro as the working path in the meantime. libfuturo's current single-span `lf_load` lacks a BIOS slot, so the handoff must name its contract extensions. Playstead stays longer-term. |

Primary evidence and tradeoffs:
[ZIP/profile discovery](../../preparation/2026-10-30-zip-profile-discovery.md),
[delivery/host discovery](../../preparation/2026-10-30-player-delivery-host-discovery.md),
[scope review](../../preparation/2026-10-30-gaming-scope-review.md).
