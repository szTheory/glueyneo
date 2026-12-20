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
