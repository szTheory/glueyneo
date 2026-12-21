# Corpus inventory

This directory holds the tracked, path-free corpus title index introduced by
the v0.6 corpus harness. The index identifies titles by a stable opaque label
and, only for the five already-public sets, a public set ID. It contains no
local paths, archive names, media bytes, per-title results or private hashes.

An inventory is frozen by `inventory_id`, the SHA-256 of its canonical `titles`
array. Any membership change creates a new ID and invalidates comparisons
across inventories. The private overlay that maps opaque labels to local
archives lives under ignored `local/` and is never tracked.

Plan 23-03 adds the first inventory and the private orchestrator. This file
exists so the release source archive always has a valid pathspec for the
registered `corpus/inventory` path.
