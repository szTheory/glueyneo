# Plan 05-03 architecture checkpoint

Date: 2026-10-20. Decision pending; no media-format change is selected.

## Execution position

- Workstream: `first-playable-game`; named step: execute Phase 05.
- Plans 05-01 and 05-02 are complete. Plan 05-03 is incomplete; 05-04 and
  named verification have not started.
- Current task: 05-03-02, native sprite behavior needed to render the selected
  guest state. Fixed-tile rendering and shared native consumer/capture paths
  are implemented, but selected-title and frontend acceptance remain pending.
- Runtime checkpoint: `536333be6b66ccca4ca64507015501c8a38ae4dc` on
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

## Evidence and verification

- Fresh `cmake --build --preset owned-debug`: exit 0.
- Fresh `ctest --preset owned-debug -R
  '^(mvs_board_behavior|mvs_media_contract)$' --output-on-failure
  --no-tests=error`: 2/2 passed, including the fractional-Y rejection test.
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

## Decision required

Recommended: extend the media contract with a versioned GNMV v3 vertical-zoom
role for the existing 0x20000-byte board data, plus a versioned native loading
path. Preserve existing v1/v2 behavior and explicit unsupported outcomes when
required data is absent. Keep the owned renderer and both consumers on the
same native semantics; add no runtime dependency or synthesized table.

The implementation would include importer and loader validation, explicit
ownership and resource bounds, independent original lookup/pixel fixtures,
index boundaries, short/missing/malformed/duplicate-role inputs, legacy
compatibility, and instance/reset isolation. Private data remains a local
input; public tests use original synthetic data.

Alternative: retain the current rejection and leave 05-03 incomplete. Repeating
the unchanged invocation cannot resolve this contract gap.

This changes the plan's current assumption that no public ABI/bundle-format
change is selected. [AGENTS.md](../../../../../AGENTS.md) and
[DEVELOPMENT.md](../../DEVELOPMENT.md) require architecture/scope decisions
to be escalated. No schema or runtime extension has been made.

## Continuation

Await the user's media-contract decision. After approval, continue the
existing execute step from task 05-03-02 with a fresh executor carrying this
checkpoint and the decision. Resume command:

`$gsd-execute-phase 05 --ws first-playable-game`

Reconcile committed work first; do not replay completed CPU repairs or
restart plans 05-01/05-02. Finish 05-03 acceptance before 05-04. Pause before
named verification and before another phase, as required by AGENTS.md.
