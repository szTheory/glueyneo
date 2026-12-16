# Proposed continuation milestone: frontend boundaries

Inspected 2026-10-25. **Dated research and recommendations, not allocated scope,
an implementation contract, or qualification evidence.** Current milestone
documents own any subsequently adopted requirements. Local implementation read
at `f33227d351cb2b2b9ecdee4a2f97ad9299659682`; no emulator or frontend tests ran
for this review. No commercial media or private outputs were inspected.

## Established local behavior

The [adapter](../../src/libretro/libretro_core.c#L721) returns zero state size,
fails serialization and restoration, and exposes no memory regions. These are
honest unsupported results. Adding save-state and save-memory support is new
consumer behavior, not merely exposing an already completed serializer.

The [native image](../../src/instance.c#L57) allocates 64 KiB MVS save RAM;
guest writes are gated by the modeled save-RAM-unlock latch
([word writes](../../src/instance.c#L1421),
[byte writes](../../src/instance.c#L1605)). This is evidence of modeled volatile
storage, not evidence of file durability or a guest-visible save feature.

## Findings from primary sources

### State size and compatibility

The unchanged [vendored libretro header](../../third_party/libretro/libretro.h#L8581)
is pinned by its [notice](../../third_party/libretro/NOTICE.md) to
`2b96a82bd8479bb3547d271e1eefadc82dd2161e`. Its ordinary contract requires a
serialization size that never increases between successful content load and
unload. A serialize buffer smaller than that size fails. A fixed, content-bound
maximum is therefore the simplest compatible direction. Do not make a state
become larger only after the first sound event, interrupt, dirty page, or frame.

The same header [defines serialization quirks](../../third_party/libretro/libretro.h#L4084)
for initialization requirements, negotiated variable sizing, incomplete state,
same-session-only state, endianness, and platform dependence. Those flags expose
limitations; they do not validate complete state, fresh-instance continuation,
or cross-build compatibility. Prefer complete supported-boundary state and an
explicit compatibility identity. Do not adopt quirks as substitutes for the
milestone's continuation goal. Exact buffer handling remains downstream design.

### RetroArch is a different persistence consumer

RetroArch v1.22.2 resolves to commit
`69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576` (GitHub tag API inspected). In its
[save implementation](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/save.c#L88),
autosave retains a pointer to the core's memory, periodically compares/copies
bytes, then writes its copy. Loading save files copies bytes into the exposed
memory and can truncate oversized input. The ordinary path supplies no native
generation/acknowledgment exchange. Inference: the stronger native persistence
contract cannot be claimed for this adapter by wiring up a pointer alone.

Keep the exposed save-memory address valid for the frontend's retention period,
including successful and rejected state loads; a shadow-image swap must not
leave autosave reading freed memory. Direct frontend writes also bypass guest
write hooks. The adapter needs an explicitly tested treatment of initialization,
state loading, and external memory updates. Do not claim strict malformed-file
rejection or crash-atomic durability from RetroArch's buffer interface. These
are consumer-specific limits, not reasons to put filesystem policy in the core.

RetroArch's [state-load callback](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c#L1031)
backs up exposed SRAM and restores it after deserialization when
`block_sram_overwrite` is enabled. Its
[configuration example](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.cfg#L1000)
lists that option as false by default. The
[undo-load path](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c#L174)
also applies SRAM preservation. Inference: with preservation disabled, including
SRAM in complete state permits historical SRAM to replace the current buffer;
with preservation enabled, the resulting machine combines restored transient
state and current SRAM. Neither policy simultaneously promises exact historical
continuation and preservation of newer guest-visible SRAM. Requirements must
name the policy and test both frontend configurations without conflating them.

### File identity differs from core-state identity

The same [state implementation](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/tasks/task_save.c#L934)
recognizes its `RASTATE` container and sends its core payload to the core; it
also accepts the older bare-core form. Accordingly, sharing a native state
payload does not imply byte-for-byte interchangeability with every RetroArch
state file. The frontend may retain additional replay/achievement metadata.
Preserve the distinction among native payload, frontend file, replay history,
and durable-save bytes. Claim interchange only after an actual consumer test.

## Directional recommendations

| Decision | Recommended direction | Strongest alternative and tradeoff |
|---|---|---|
| Public value | Native fresh-instance continuation plus ordinary RetroArch save/load for existing supported modes, with original public fixtures and separate local selected-MVS evidence | Native-only first reduces frontend work but would miss the user's chosen playable consumer |
| Boundaries | Native supported safe boundaries; libretro frame-call boundaries; complete guest continuation state | Arbitrary mid-instruction/host-callback capture expands cost without a demonstrated consumer |
| Save RAM | Native generation/ack safety; conventional frontend SAVE_RAM with named, tested policy and narrower host guarantees | Core-owned file I/O gives more policy control but violates current host/core separation and duplicates frontend behavior |
| Save-state restore policy | Exact continuation restores snapshot guest SRAM; host durability bookkeeping must not be restored from old snapshots; explicitly document any frontend SRAM-preservation deviation | Always retaining current SRAM avoids one overwrite mode but breaks exact historical continuation and may alter guest behavior |
| Buffer lifetime | Stable frontend-visible save-memory lifetime across restore and autosave; atomic failure must retain usable live state | Re-querying pointers informally is unsafe because the inspected frontend retains them |
| Scope honesty | Existing MVS backup RAM only; exclude unimplemented memory cards and general AES/board-wide NVRAM interoperability | Broad save-media coverage requires hardware work unrelated to proving current continuation |
| Dependency policy | Small owned state boundary and thin adapter; reuse current audited primitives | New serializer/compression/framework dependencies add tree and compatibility cost without established value here |

The save-policy row is a required explicit downstream decision, not a wire/API
design. Native persistence should preserve newer pending writes against stale
acknowledgments; that is different from forbidding the user to intentionally
restore historical guest memory. A host may need a documented branch/conflict
policy before replacing an already durable file with that restored history.

## Evidence to require downstream

- Same media/configuration and same post-restore inputs produce matching guest
  results, frame bytes, PCM bytes and deterministic timing from an uninterrupted
  baseline, including sound/timer/filter state. Test a fresh process or fresh
  loaded instance, not only same-handle restoration.
- Serialized size remains valid from load through the full tested workload;
  buffers at and beyond the bound behave according to the pinned API. No state
  operation submits unintended video/audio callbacks or consumes host input.
- Malformed, truncated, foreign-media and incompatible state imports fail
  without changing subsequent live continuation or losing save-memory lifetime.
- A synthetic guest writes MVS backup RAM, a host persists it, a fresh process
  imports it, and guest execution observes the prior value. A host-side byte
  comparison alone is insufficient. The selected game's bounded scene need
  not supply an invented save feature.
- Actual pinned RetroArch save/load and restart-save tests, with explicit SRAM
  overwrite settings; separate exact continuation from current-SRAM-preserving
  behavior. Test frontend writeback and autosave pointer lifetime at seams.
- Native stale acknowledgments, restore-after-newer-write, reset/unload and
  failed-write paths remain dirty/retryable as required by the chosen contract.

Matching emitted PCM and video proves the core's output continuation. It does
not rewind frames already displayed or sound already queued by frontend/device
buffers; device queue behavior needs its own narrowly scoped observation if it
becomes an acceptance claim. Existing frontend evidence is bounded to the pinned
macOS setup, not a cross-platform guarantee.

## Confidence and reopening conditions

Confidence is high in the API/source observations, medium in the recommended
scope until complete machine-state inventory and chip restoration are proven.
The source inspection was not a fresh executable test of the packaged frontend
binary. A failed chip-continuation proof, unstable buffer lifetime, or a product
requirement to protect durable files under every frontend configuration would
change the recommendation. Raise those upstream before committing wider
compatibility promises; let installed OpenGSD discuss/plan workflows select
implementation and sequencing.
