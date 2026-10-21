# Phase 06 Plan 03 repair review

Status: implementation reviewed; final integration and current native evidence passed.
This is an execution-step repair record, not phase acceptance.

## Composition

The executor left an uncommitted composition draft without a summary or terminal
response. After the installed stall checkpoint, the user asked for a recommended
recovery and progress; execution continued inline with the draft preserved.
Its existing composition check passed. The original guest was expanded to scroll
scenery beneath stationary player/projectile strips over three input observations,
with fixed HUD overlap, transparent pixels and independent palette expectations.
Native and callback frames match. Existing clipping/wrap/zoom/buffer checks remain;
zero-width/height rejection was added. No renderer correction was required.

The expanded guest initially wrote white then green scenery palettes on every
loop, exposing its own transient white output. The failed assertion and diagnostic
were retained locally. The fixture now writes stable green directly; expected
colors and runtime rendering were not relaxed. The final focused callback check
passed 1/1. Independent read-only review of `3f5c7be8` found the original guest,
expected pixels, shared-consumer comparison and documentation sound.

## Frame and cadence accounting

Chronological regressions reproduced accumulated instruction excess over a
logical-frame horizon and MVS reporting the fixture's 60 Hz. Both complete
unittest reports were classified RED_EVIDENCE_OK before the repair (`5467936f`).
The internal frame helper now carries actual excess per instance; the raw
minimum-cycle-budget API retains its contract. Native runner and adapter frame
consumers use the same seam. Existing raster, sound/calendar and interrupt
accounting advances only from actual clocks, and reset/load clears carry.

MVS metadata uses the source-derived 12 MHz / 202,752-clock model. GNFX retains
60 Hz across load/unload/reload. AV updates occur once inside the first
retro_run after load, following the pinned libretro header. Rejected updates
emit a fixed warning and leave host pacing unqualified. The existing original
public fixture builder is linked only into the test consumer for real content
transitions; no dependency or runtime fixture copy was added.

The primary SNK scan was fetched again and its bytes match the existing source
hash; printed Hardware page 1 corroborates the CPU clock. Raster counts retain
pinned MAME differential ancestry. No physical cadence measurement is claimed.

## Review finding and regression

Independent timing review found an existing early-return defect: a deferred IRQ
update failure could leave elapsed clocks zero after CPU/raster work had already
advanced. This also defeated the helper's failed-frame prefix. A new original
guest regression reproduces the actual nonzero raster / zero elapsed mismatch;
its complete report was classified RED_EVIDENCE_OK (`5863430d`).

The common result finalizer now publishes actual elapsed clocks, instructions,
overshoot and reason for every execution return while preserving status and
boundary/failure detail. The regression checks raw and logical calls, retained
prefix/carry, reduced next budget and first-failure preservation. It passes 1/1;
the original frame/cadence checks pass 2/2. Independent re-review found the defect
fixed and no separate actionable issue in the bounded timing scope. The final
implementation is committed in `f917ca4d`.

## Integration

Final current-source public checks passed 72/72 in 134.73 seconds. The final
sdk-asan-ubsan board/callback selection passed 2/2 in 72.72 seconds. All six new
calibration cases completed. T0 and three exact visual references are unchanged.
One reference includes animated enemy feet and changed after clock accounting;
direct before/current full-frame and crop review found an unchanged palette set
and surrounding scenery. The earlier failed comparison is preserved. The same
patch/claim, capture schedule and thresholds were retained, with an explicitly
reviewed current calibration digest frozen before new acceptance.

Ten fresh current-identity native invocations completed; all eight scene
predicates plus aggregate passed. A separate local verifier checked unique
pair/role records, complete frame/capture work and all current evidence identities.
This completes Plan03 only; actual frontend controlled-scene evidence and named
phase verification remain pending.
Exact calibration images, contracts and failed reports remain ignored and local.
