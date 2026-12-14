# Phase 11: Generic MVS media admission and verified manifests - Context

**Gathered:** 2026-12-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver the additive generic variable-size MVS media profile and the verified
manifests for Last Resort (`lresort`), Neo Bomberman (`neobombe`) and The Last
Blade (`lastblad`), while keeping the selected MSX and LB2 profiles accepted.
This phase owns admission and manifest verification only: variable program,
sample and sprite role sizes within board capacities, exact BIOS/fixed/
audio-program/audio-BIOS/Y-zoom roles, explicit rejection of ambiguous,
conflicting or out-of-capacity media without mutating the live machine.

It does not own actual playable routes (Phases 12–13 for Last Resort and Neo
Bomberman), CPU/board gap closure (Phase 14), regression controls and release
(Phase 15), or a batch compatibility sweep. The core implementation already
exists on this branch in commit `0c4e968f`; planning must verify and complete
it rather than re-implement it.

</domain>

<decisions>
## Implementation Decisions

### Media contract and state identity
- Keep the committed board-capacity limits as the public generic contract: program `1..0x500000` even, samples `1..0x1000000`, sprites `1..0x3000000`, with BIOS, fixed, audio program, audio BIOS and Y-zoom exact. — **Reversibility:** costly — the limits are documented public media-contract values and are encoded in the native loader, Libretro adapter, importer budgets and tests; changing them later touches all of those plus the documented supported-set guidance.
- Generic sets share state configuration V1 (value 2) with MSX. — **Reversibility:** one-way — the state configuration is a persisted state identity; introducing a new value later would change save/state meaning and require re-proving the state contracts, while the media image digest already separates titles.

### Decided autonomously
- [Evidence] Q: "Synthetic fixtures only, or also the private real archives?" → Selected: "Both — keep the public synthetic contract tests and add a local import of the three private sets with path-free receipts" — additive local evidence with no public contract change.
- [Evidence location] Q: "Where do private real-set receipts live?" → Selected: "Ignored `build/phase11/`, path-free, consistent with prior phases" — ignored output can be deleted and regenerated.
- [Tooling] Q: "Add a new sweep harness now?" → Selected: "No — use the existing `mvs_importer --selected` per set; the sweep is a later-milestone item" — no new code and the roadmap does not allocate a sweep to this phase.
- [Docs] Q: "Name all five verified sets in the player message and error docs?" → Selected: "Yes — already updated in `0c4e968f`" — wording only.
- [Scope] Q: "Is The Last Blade playable route part of Phase 11?" → Selected: "No — manifest admission only; LR/NB routes are Phases 12–13, `lastblad` route deferred" — a scope note with no code impact.
- [Tests] Q: "Where do generic-profile contract tests live?" → Selected: "Existing `tests/mvs/test_mvs.c` plus CTest `mvs_generic_profile_contract`" — follows the existing media/LB2 contract pattern.
- [Rejection] Q: "What happens when one archive holds more than one complete verified set?" → Selected: "Stable `ambiguous` rejection independent of ZIP order, no output, live machine untouched" — already implemented and tested; a local change if revisited.

### Claude's Discretion
None — every question was answered or decided with a recorded reason.

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/host/mvs_archive.c` — finite `source_member` tables and the stable try order MSX, LB2, Last Resort, Neo Bomberman, The Last Blade; existing size/CRC-32/SHA-1 verification, word-swap, concatenation and even/odd lane transforms.
- `src/instance.c` — `gn_mvs_region_size_valid()` centralizes exact versus generic role-size validation; `gn_build_mvs_candidate()` rejects before replacing the live image.
- `include/glueyneo/glueyneo.h` — `GN_MVS_PROFILE_GENERIC` (`0x47454e4d`) is the additive public profile identifier.
- `src/libretro/libretro_core.c` — accepts the generic v3 bundle and names the five verified sets in the unsupported-set message.
- `tools/mvs/mvs_importer` — `--selected <game.zip> <bios.zip> <out.gnmv>` normalizes a verified set for local evidence.
- `tests/mvs/test_mvs.c` — synthetic ZIP fixtures, normalization/load checks, capacity rejection, merged-archive ambiguity, and the `--generic-profile-contract` entry point.
- Private `local/compat-corpus/` — the three real archives plus `corpus.json` member verification and the shared BIOS; ignored and path-free by policy.

### Established Patterns
- Exact-size MSX/LB2 contracts stay unchanged; the generic profile is additive and v3-only.
- Rejection is fail-closed and leaves the current machine and its history intact.
- Public synthetic fixtures prove behavior; private real-media receipts stay ignored and path-free.
- Import comparison ceilings and resource budgets are documented and tested.

### Integration Points
- Host importer selection and normalization in `src/host/mvs_archive.c`.
- Native media validation in `src/instance.c` and bundle acceptance in `src/libretro/libretro_core.c`.
- CTest registration in `CMakeLists.txt` (`mvs_media_contract`, `mvs_lb2_profile_contract`, `mvs_generic_profile_contract`, `mvs_import_contract`, `mvs_lb2_import_contract`, `mvs_import_max_horizon`).
- Documentation in `docs/mvs-media.md`, `docs/ownership-and-errors.md` and `docs/first-play.md`.

</code_context>

<specifics>
## Specific Ideas

- Treat `0c4e968f` as the implementation baseline; the plan should add missing verification/evidence, not rewrite the loader.
- Verify the three real private archives locally with `mvs_importer --selected`, keep path-free receipts under ignored `build/phase11/`, and do not commit media, paths or private identifiers.
- Confirm the selected MSX and LB2 profiles still import and load unchanged as regression controls.

</specifics>

<deferred>
## Deferred Ideas

- Batch compatibility sweep over the private corpus (the proposal's Phase C) — not allocated to v0.4 by the roadmap.
- A playable route for The Last Blade (`lastblad`) — admission only in v0.4; phases 12–13 cover Last Resort and Neo Bomberman.
- The deferred corpus titles (`mslug3`, `garou`, `sengoku3`, `lbowling`) remain unsupported-set rejections and are outside v0.4.

</deferred>
