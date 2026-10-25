---
id: SEED-261024-kuv
status: dormant
planted: 2026-10-24
planted_during: first-playable-game / Phase07 verify-work
trigger_when: "when planning measured optimization, frontend host pacing, shared-host integration, or reproducing slowdown under concurrent development load"
scope: unknown
---

# SEED-261024-kuv: Measure host contention and evaluate scheduling policy for smooth playback

## Why This Matters

During the bound Phase07 listening session, the user confirmed recognizable music
and firing but reported intermittent slowdown while running many concurrent
software-development sessions. Host contention is a hypothesis, not a diagnosed
cause. The user remembers older Neo Geo emulators running on much slower hardware
and wants responsive playback without manually suspending unrelated work.

## When to Surface

**Trigger:** measured optimization, frontend pacing, shared-host integration, or a
repeatable slowdown/underrun report under concurrent load. Surface during the
next matching milestone discussion; this is not new Phase07 gap work.

## Scope Estimate

**Unknown.** Start with a bounded measurement spike and choose fixes from its
results. Do not commit to a new scheduler, framework or core threading model.

## Investigation

1. Identify the exact optimized/core/frontend build and workload. Compare quiet
   and controlled loaded runs at equal guest work; measure core frame cost,
   host frame deadline misses, scheduling delay and audio underruns. Separate
   diagnostic tracing/recording overhead, memory pressure and thermal effects.
2. Distinguish emulated original-hardware slowdown from core execution cost and
   host pacing. Preserve deterministic guest time and original slowdown.
3. Compare reducing/deprioritizing background build/test concurrency with
   suitable macOS QoS for frontend latency-sensitive work, existing RetroArch
   audio/pacing options and any measured core hot spots. Scheduler priority is
   not a guaranteed CPU reservation. Raising every worker's priority defeats
   prioritization; avoid unmeasured realtime or affinity changes.
4. Clarify quota versus priority: Linux cgroup cpu.max is a consumption ceiling;
   cpu.weight is relative allocation under contention. Container limits are not
   a portable macOS desktop reservation mechanism. Record platform differences.
5. Keep host scheduling, wall clock, audio devices and process policy outside
   the deterministic native core. Prefer existing host or local automation
   controls; changes in other projects need separate authorization.
6. Add a repeatable benchmark/diagnostic entrypoint if justified. Use CI for
   deterministic pacing/queue regressions where stable; do not add noisy shared
   runner realtime thresholds or commercial media to public CI.

## Breadcrumbs

- [Development policy](../milestones/ws-first-playable-game-2026-10-24/DEVELOPMENT.md#headless-development-and-shared-desktop): optimized vs Debug, host load and guest-time boundaries.
- [Phase07 UAT](../milestones/ws-first-playable-game-2026-10-24/phases/07-sound-and-scenario-qualification/07-UAT.md): listening observation and unqualified slowdown context.
- [Native sound contract](../../docs/audio-contract.md): conversion cost and frontend-owned device behavior.
- [Roadmap](../milestones/ws-first-playable-game-2026-10-24/ROADMAP.md): measured optimization and shared-host longer horizon.

## Source notes

Inspected2026-10-24; primary-source API semantics, not measurements of Glueyneo:

- [Apple QoS guidance](https://developer.apple.com/library/archive/documentation/Performance/Conceptual/EnergyGuide-iOS/PrioritizeWorkWithQoS.html): work competes for finite resources; QoS communicates importance and influences scheduling. This archived guide also describes thread/QoS mechanisms; verify current macOS APIs at implementation time.
- [Apple Dispatch QoS classes](https://developer.apple.com/documentation/dispatch/dispatchqos/qosclass-swift.enum): task priorities and scheduling classes; no hard reservation claim.
- [Linux cgroup v2 CPU controller](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html): cpu.max maximum bandwidth and cpu.weight relative weight. A moving documentation URL; pin the target kernel/tool revision if implementing.

## Notes

Captured with gsd-capture --seed. No OS priority, QoS, quota, frontend setting,
system permission or background developer process was changed.
