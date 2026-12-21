# Corpus baseline

This directory holds the tracked, path-free baseline inventory. A baseline is
point-in-time evidence bound to an inventory ID, source revision, catalog
digest, plan digest and the exact media caps. It records each corpus title as
`media_rejected`, `load_rejected` or a `run_outcome`, with an explicit
denominator.

`media_rejected` is a media-capacity or identity result, not an emulation
failure. The baseline is a measurement, never a pass/fail gate, and the private
per-title detail stays under ignored `local/`.

Plan 23-04 adds the first measured baseline. This file exists so the release
source archive always has a valid pathspec for the registered
`corpus/baseline` path.
