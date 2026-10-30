# Product roadmap — Glueyneo

**Updated:** 2026-10-30 during v0.3 initialization.
**Authority:** This file owns rolling product direction for this workstream.
[ROADMAP.md](ROADMAP.md) owns execution phases; [REQUIREMENTS.md](REQUIREMENTS.md)
owns the current proposed deliverable. Planning milestones are not package
versions. The selected direction is approved; the proposed requirements and
phase roadmap still need their workflow confirmations.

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

Preferred delivery sequence, to become execution phases after confirmation:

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
3. **Downloaded player delivery and Playstead provider handoff.** Complete the
   source-to-release-to-install-to-play consumer proof and core metadata/docs,
   preserving the existing release controls. Finish a narrow source-linked
   handoff for the consumer. Documentation and useful incremental artifacts
   already accompany earlier slices; this is not a reason to delay first play.

No implementation is claimed. P1 is the current gaming scope; a two-player
requirement would be an explicit addition. Exact set/layout/checkpoint and
memory budgets belong to discussion/design after these requirements are agreed.

## Next preferred — actual Playstead play

Implement and prove a Playstead-owned consumer using supported content and
exact source/artifact/config identities: library action → load → working
controls/picture/sound → declared progress handling → orderly library return.
The shortest candidate is an external RetroArch host plus Glueyneo core;
current Playstead still needs composite artifact/BIOS/adapter work. Its working
tree is active and must be rechecked before implementation.

**Promotion trigger:** ordinary RetroArch play is useful, provider artifacts
and policies are available, and the consumer project is explicitly scoped.
A handoff, fixture harness or direct RetroArch run does not satisfy Playstead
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

Primary evidence and tradeoffs:
[ZIP/profile discovery](../../preparation/2026-10-30-zip-profile-discovery.md),
[delivery/host discovery](../../preparation/2026-10-30-player-delivery-host-discovery.md),
[scope review](../../preparation/2026-10-30-gaming-scope-review.md).
