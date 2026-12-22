# Corpus coverage

This directory holds tracked, path-free corpus aggregates. An aggregate records
counts by classification and baseline class, decode cell/family identifiers and
frequencies, bounded frame/counter buckets, public set IDs only, and the exact
source, catalog, plan and inventory identities.

It never contains local paths, archive names or bytes, captures, PCM, private
set names, per-title PC/opcode rows for non-public titles, or any hash of
private media, a normalized bundle or a save.

Plan 23-04 adds the first aggregate and its negative-control tests. This file
exists so the release source archive always has a valid pathspec for the
registered `corpus/coverage` path.

Phase 25 adds the additive `mvs-corpus-aggregate/v2` aggregate, which carries a
validated registry family name in every decode cell instead of the Phase 23
`unknown` constant, and the path-free `mvs-corpus-family-delta/v1` record that
binds each later family batch's before/after fault counts. The frozen Phase 25
baseline aggregate is `corpus-25-baseline-aggregate.json`; later batches write
their own after-state and delta. None of these records contains a local path,
archive name or bytes, private hash, per-title row for an anonymous title, or a
private matrix cell. The family map that names the families is generated from
the compiled registry at `corpus/generated/opcode-families-v1.json`.

The Phase 25 batch deltas form a reconciled chain: `corpus-family-delta-25-02.json`
through `corpus-family-delta-25-09.json` keep the denominator at 19, and each
batch's `before` block equals the previous batch's `after` block, including the
source revision, catalog, plan, inventory and run identities. The final
`corpus-family-delta-25-09.json` records identical before and after family
counts because plans 25-07 and 25-08 changed only tests and documentation; its
`closed_families` and `new_families` are empty and every
`by_classification_delta` value is zero. A newly surfaced family is always
recorded in `new_families` and `docs/testing.md` as measured next input, never
silently closed.

Phase 27 records the protected-board fail-closed change as
`corpus-27-aggregate.json`, the v2 baseline `corpus/baseline/corpus-27.json`
and the before/after delta `corpus-delta-v2-27.json`. KOF98, Garou, Metal Slug 3
and KOF2002 now declare their recognized-unimplemented transforms, so each is
rejected at import with `transform_unsupported` (exit 15) instead of running
with encrypted program or graphics bytes. That import-stage outcome is counted
under the existing `media_rejected` baseline class, not `load_rejected`, because
the established contract reserves `load_rejected` for a catalog-load failure
after a successful import; the four titles are exactly the four
`transform_unsupported` classifications in the aggregate. The measured run keeps
the denominator at 19 and the frozen inventory identity, and the four public
fixture titles stay `pass` at 600 frames. The aggregate, baseline and delta are
path-free: they contain no local path, archive name or bytes, private media hash,
anonymous per-title row, or private matrix cell. The private matrix stays
outside Git and CI.

Phase 28 records the milestone breadth claim as `corpus-28-breadth.json`. Its
five rungs are media-admitted, boots, attract, start-observed and input-driven
playable, and each rung is measured only over the previous rung's observed
titles, so every denominator is the previous observed count. Input-driven
playable additionally requires a completed 600-frame active run, an observed
start and a non-empty input schedule; boot, attract or start observation alone
never reaches it. Attract is `unknown` where the receipt cannot distinguish a
fault before the start handoff from one after it. Per-title rows name only the
already-public set IDs; every other title contributes an anonymous count. The
record is path-free and binds the same source, core, catalog, inventory, plan
and run identities as its companion baseline, aggregate and delta. The private
matrix stays outside Git and CI.
