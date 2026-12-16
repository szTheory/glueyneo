# Plan 05-03 architecture decision and resolution

## Current resolution — 2026-10-20

Plan 05-03 is complete. After the user-approved additive GNMV v3 extension, a
fresh maintained no-input invocation requested and completed 600 frames with
no runtime failure. The exact invocation/report/frame binding was revalidated,
and direct inspection of the bound 320x224 frame identifies the selected
Metal Slug X title logo and insert-coin prompt. This establishes the plan's
bounded native guest-title rendering evidence; it does not establish active
gameplay, post-boundary stability, or selected-media RetroArch acceptance.

The zoom-table decision below remains current: role 8 carries the exact
0x20000-byte Y-zoom table via an additive versioned loader, with GNMV v1/v2
and `gn_load_mvs` compatibility preserved. Plan 05-04 is the next plan; named
verification and shipping remain unstarted. See
[05-03-SUMMARY.md](05-03-SUMMARY.md) for commits, source identities, tests,
review closure, and limitations. The checkpoint that follows records the
earlier unresolved state as decision provenance only.

## Historical architecture checkpoint

Date: 2026-10-20. Decision approved by the user: “yes i approve — recommended versioned GNMV v3 zoom-table role and versioned native loading path, preserving v1/v2 behavior”.

## Execution position

- Workstream: `first-playable-game`; named step: execute Phase 05.
- Plans 05-01 and 05-02 are complete. Plan 05-03 is incomplete; 05-04 and
  named verification have not started.
- Current task: 05-03-02, native sprite behavior needed to render the selected
  guest state. Fixed-tile rendering and shared native consumer/capture paths
  are implemented, but selected-title and frontend acceptance remain pending.
- The architecture decision authorizes additive GNMV v3 media carrying the
  exact 0x20000-byte board Y-zoom role and an additive native loading path.
  Existing GNMV v1/v2 parsing and `gn_load_mvs` behavior stay compatible;
  missing or malformed v3 data fails closed. The implementation remains in C,
  adds no dependency, synthesizes no lookup table, and copies data into each
  instance. Plan 05-04 assertions are being aligned with this format while
  retaining its actual selected-title/frontend acceptance requirements.
- Runtime checkpoint: `f82c0106d67517f524c8616f3c9c8ee2dc2660c9` on
  `docs/first-playable-game-milestone`. CPU repairs through SUBI immediate
  register widths are committed and independently reviewed.

## Reproduced constraint

The latest changed-runtime invocation failed with `native_video_unavailable`
and produced no frame. Its valid private diagnostic reported a populated
palette and fixed tilemap, visible sprites, and fractional vertical zoom.
Earlier credit-overlay frames do not belong to this invocation and do not
establish selected-title acceptance.

`gn_mvs_sprite_zoom_supported()` rejects visible sprites whose vertical zoom
is not `0xff`; the renderer returns `GN_STATUS_UNSUPPORTED_PROFILE`.
GNMV v2 and the current native media contract admit seven fixed region roles
and do not carry the separate vertical-zoom lookup region. A read-only check
found the required 0x20000-byte table in the existing private local inputs.
This is a contract decision, not an unavailable-input blocker.

The actual title screen's exact zoom requirements remain unknown: no image
was produced from the current sprite state. The narrower established fact is
that the current rendering path cannot render that state.

## Fresh v3-path development result

After the approved v3 extension, the maintained no-input route was run again
and its invocation-matched frame was revalidated with
`phase05-03-extract.py --inspect-capture`. The guest executed and produced a
320x224 frame with visible graphics; the coarse diagnostic still reports
fractional-Y sprites. Visual inspection shows a partial scene, not a
recognizable selected attract/title screen. The run ended at an unsupported
main-CPU `SUB.W Dn,(d16,An)` form. This new frame supersedes the former
no-frame outcome for the v3 runtime only; it does not establish GAME-02 or
frontend acceptance. The private report, capture, media identities and exact
instruction location remain local.

The v3 path now has focused coverage for native/importer validation, reset and
owned-copy behavior, v1/v2 compatibility, the Libretro C-core v3
`retro_load_game` dispatch, malformed count rejection and successful recovery.
The independent reviewer found no remaining v3 format, bounds, ownership or
security defect; its Libretro integration-coverage warning was addressed by
the new C-core load test. See the fresh bounded results below.

## Evidence and verification

- Fresh `cmake --build --preset owned-debug`: exit 0.
- Fresh `ctest --preset owned-debug -R
  '^(mvs_board_behavior|mvs_media_contract)$' --output-on-failure
  --no-tests=error`: 2/2 passed, including the fractional-Y rejection test.
- Fresh v3-path checks: `mvs_media_contract`, `mvs_import_contract`,
  `mvs_failure_diagnostics`, `mvs_callback_contract` and
  `mvs_board_behavior` passed 5/5; Libretro smoke tests passed 80/80.
- Fresh maintained guest run plus exact sidecar revalidation produced a
  partial, guest-derived frame, but stopped at an unsupported CPU instruction;
  selected attract/title acceptance remains open.
- Independent read-only review confirmed the renderer and media-contract seam.
- [Media source register](../../../../../docs/mvs-media.md), S38/S38a:
  MAME revision `31e52312c59e4d60d70235118bcbccd220f5232e` declares a
  separate `000-lo.lo` 0x20000-byte region and indexes vertical zoom using
  the zoom byte and scanline. This is pinned differential implementation
  evidence, not hardware qualification.
- The cited SNK specification documents reduction levels, but does not supply
  the exact lookup table or a replacement algorithm. A generated approximation
  is not supported by the current evidence.
- Exact invocation identities, failed outputs, asset checks and prior captures
  remain ignored and private. No commercial data is added to Git or public CI.

## Approved implementation boundary

Implementation evidence includes importer and loader validation, explicit
ownership and resource bounds, independent original lookup/pixel fixtures,
index boundaries, short/missing/malformed/duplicate-role inputs, v1/v2
compatibility, and instance/reset isolation. Private data remains a local
input; public tests use original synthetic data. The selected archive's table
identity is verified against the pinned MAME source register, while that
reference remains differential implementation evidence rather than hardware
truth. No MAME/GPL implementation code or private table bytes are copied.

## Continuation

Continue the existing execute step from task 05-03-02 with the approved
decision. Reconcile commits first and do not replay completed CPU repairs or
plans 05-01/05-02. Resume command:

`$gsd-execute-phase 05 --ws first-playable-game`

Reconcile committed work first; do not replay completed CPU repairs or
restart plans 05-01/05-02. Finish 05-03 acceptance before 05-04. Pause before
named verification and before another phase, as required by AGENTS.md.
