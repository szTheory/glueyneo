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
