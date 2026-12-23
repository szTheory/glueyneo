# Breadth coverage at milestone close

This is the one current document for the milestone breadth claim. The corpus is
private and ignored, the measurement is path-free, and every number below is
copied from two tracked artifacts at the identities stated in this document:
`corpus/coverage/corpus-28-breadth.json` (the five-rung record) and
`corpus/coverage/corpus-delta-v1-28.json` (the before/after delta). No count is
hand-written, rounded or restated from an earlier measurement.

The ladder has five separate rungs: media-admitted, boots, attract,
start-observed and input-driven playable. Each rung is measured only over the
titles observed at the previous rung, so every rung's denominator is the
previous rung's observed count. Boot, attract or start observation alone never
reaches the playable rung; no title is called playable without the input-driven
predicate.

## Identities

- source_revision: 0d7d4e10fee26ab86c64468d281883f1315b98f8
- core_sha256: 66cd2a7eddb2666245edac3bb4b4d0d97a6dec0163b4db01591f4df834bcee2a
- catalog_sha256: a149086de0feca2aa249e66c2a82da83ca3c62e022398ed698a9fecd85f065be
- inventory_id: 09b8fa52407275fa509e8dc79fbf0b0cc1f9d5a347811316a5832b9461be24a7
- plan_sha256: acfe326f39dd4573394cbc4a7a87d26df6de31cdf10826d5ec4d3f1c9f848b1d
- run_id: 5b50f88adcabfea27a3ad0f6967130eda45a20e49b2fba10269548100ca92285

The denominator is 19 titles, 19 covered and 0 missing, so the first rung is
measured over the full frozen inventory.

## Rung counts

| Rung | Denominator | Observed | Not observed | Unknown |
| --- | --- | --- | --- | --- |
| media_admitted | 19 | 15 | 4 | 0 |
| boots | 15 | 15 | 0 | 0 |
| attract | 15 | 7 | 0 | 8 |
| start_observed | 7 | 7 | 0 | 0 |
| input_driven_playable | 7 | 7 | 0 | 0 |

The input-driven playable rung additionally requires a completed 600-frame
active run, an observed start indication and a non-empty input schedule; a
shorter run, a start observation without a schedule, or a non-pass
classification does not reach it. Attract is `unknown` where the receipt cannot
distinguish a fault before the BIOS-to-cartridge handoff from one after it, so
those titles are neither counted as observed nor as failed.

## Measured corpus delta

| Baseline class | Before | After |
| --- | --- | --- |
| load_rejected | 0 | 0 |
| media_rejected | 15 | 4 |
| run_outcome | 4 | 15 |

The frozen before baseline is `corpus/baseline/corpus-v1.json`; the after
baseline is `corpus/baseline/corpus-28.json`. The delta's
`by_classification_delta` is quoted exactly as measured, not explained:
`{"board_fault": 3, "media_set_mismatch": -15, "pass": 3,
"transform_unsupported": 4, "unsupported_cpu_encoding": 5}`.

## Deferred classes

`unsupported` means the feature is recognized and deliberately not implemented,
and the corresponding import fails closed. `unknown` means the corpus
requirement is not established by the current evidence.

| Deferred class | Requirement | Outcome | Evidence |
| --- | --- | --- | --- |
| kof98_transform | PROT-F01 | unsupported | Phase 27 declared the KOF98 transform; import fails closed with transform_unsupported. |
| sma_transform | PROT-F02 | unsupported | Phase 27 declared the SMA transform; import fails closed with transform_unsupported. |
| k2k2_transform | PROT-F03 | unsupported | Phase 27 declared the K2K2 transform; import fails closed with transform_unsupported. |
| sma_fixed_layer_512k | PROT-F04 | unsupported | Phase 27 declared the SMA fixed-layer 512K transform; import fails closed with transform_unsupported. |
| adpcm_b | DIFF-F01 | unsupported | The optional ADPCM-B role exists but no sound path is implemented. |
| raster_irq2 | DIFF-F02 | unknown | Raster IRQ2 frequency is not measured. |
| bios_variants | DIFF-F03 | unknown | The Europe MVS 2 BIOS row is admitted; AES and Universe BIOS observer evidence does not exist. |
| full_isa | LONG-F01 | unknown | Full instruction-set frequency is not measured. |

## What this does not claim

- No hardware truth follows from agreement with any reference emulator; a
  reference emulator's output is not automatically hardware truth.
- No full-ISA support, no AES support, no Universe BIOS support, no ADPCM-B
  support and no raster IRQ2 support.
- No KOF98 admission, no SMA admission, no K2K2 admission and no 512 KiB
  fixed-layer admission; those protected boards stay recognized-unimplemented
  and fail closed at import.
- No per-title private result is published; only already-public set IDs appear
  as rows and every other title contributes an anonymous count.
- No playable claim outside the bounded input-driven predicate above, and no
  claim that the bounded 600-frame run is a complete game session.

## Evidence limits

- The corpus is private and ignored. The tracked record, the baseline and the
  delta carry counts, public set IDs and digests of public identities only; the
  private per-title matrix stays outside Git and CI.
- The measurement is point-in-time evidence. A change to the runner, catalog,
  frozen inventory or a bound source requires a new measurement and a new
  linked record rather than an edit to this one.
- The five rungs are claims about this emulation's observed behavior over the
  frozen 19-title inventory, not a broad hardware or platform compatibility
  claim.
