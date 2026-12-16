# Proposal: generic MVS loading and compatibility sweep (next milestone)

Date: 2026-12-10
Status: proposal for owner approval; not active scope
Owner: Glueyneo
Related: v0.3 ROADMAP (Phases 08–10), `docs/mvs-media.md`,
`tools/mvs/replay_route.py`, `docs/player-route-replay.md`

## Why this exists

The current player accepts exactly two pinned sets: Metal Slug X (`mslugx`) and
The Last Blade 2 (`lastbld2`). Seven other Neo Geo titles tried on the Deck were
rejected at load with `unsupported_set`. The v0.3 milestone is deliberately
scoped to the selected MSX opening and LB2 route, so broad title support is not
a v0.3 defect; it is the next product step.

The 2026-12-10 playtests also showed the depth-first loop works: three missing
68000 instructions were found and fixed in one route. The cost is Deck time and
one title at a time. A generic loader plus a local sweep would give breadth and
let us prioritize the most common gaps instead of discovering them serially.

## Current constraints

- `src/host/mvs_archive.c` has two pinned `source_member` tables with exact
  member names, sizes, CRCs, SHA-1s, roles, destinations and transforms, plus
  `SELECTED_PROFILE_MSX` / `SELECTED_PROFILE_LB2`. Anything else returns
  `GN_MVS_ARCHIVE_UNSUPPORTED_SET`.
- The native loader validates exact role sizes per profile in
  `src/instance.c`: BIOS, program, fixed, audio program, samples (profile-
  specific), sprites, audio BIOS and Y-zoom. It rejects a region whose
  `source_size` differs from `expected_sizes[role]`.
- `gn_mvs_manifest_v3` is an eight-role, exact-size contract. A generic set
  needs variable role sizes within board capacities.
- The owned 68000 subset is incomplete. The player already reached unsupported
  `ROXR.W`, `SUBA.W` and `ASL.B` forms in one route; a sweep will expose more.
- Z80, YM2610, video/raster, protection, calendar and peripherals have bounded
  coverage. Booting a title is not a playability claim.
- Private media cannot enter Git or public CI. The sweep must run locally with
  ignored inputs and produce path-free receipts.

## Proposed next milestone (working title)

**v0.4 — Ordinary MVS breadth and compatibility sweep**

**Goal:** A player can load a defined family of ordinary MVS ZIP sets with a
clear per-title status, and maintainers can sweep a private title set locally
to prioritize the next correctness work by frequency rather than by one route.

This is a breadth milestone, not a full-compatibility claim. Every title and
route remains unqualified until it has its own evidence.

### Phase A — Generic MVS archive model (host)

- Classify standard MVS members by role using name/size conventions:
  program (`*-p*.p*`, `*-p*.sp*`), fixed (`*-s*.s*`), audio program
  (`*-m*.m*`), samples (`*-v*.v*`), sprites (`*-c*.c*`), plus BIOS, SM1 and
  Y-zoom.
- Support split and merged sets; accept extra revisions only when the role
  mapping is unambiguous; reject competing complete images.
- Validate role sizes against board capacities, total expanded bytes, entry
  count and per-entry limits. Preserve the existing ZIP32/CRC/decompression
  checks.
- Emit a generic normalized bundle or a generic manifest. Keep the pinned MSX
  and LB2 tables as regression fixtures; do not remove their exact identities.
- Add a private per-set manifest option for admitted titles so a sweep can pin
  exact identities where available.

### Phase B — Native generalized media contract

- Add an additive manifest/profile path for variable role sizes within fixed
  board capacities. Preserve v1/v2/v3 loaders and the exact-size MSX/LB2
  contracts.
- Validate role presence, size ranges, layout (linear/word-swap), media limits
  and region overlap. Rejected candidates leave the current machine intact.
- Keep state, replay, save and ABI identities separate; a media-contract
  change must not silently change existing state meaning.

### Phase C — Compatibility sweep harness

- Add a local batch runner over a private title directory. For each title:
  load, boot, run a bounded frame count, and classify the stop: loader
  rejection, boot failure, title reached, gameplay reached, or fault with
  component/stage/reason/PC/opcode.
- Reuse `tools/mvs/replay_route.py` for repeatable routes and checkpoints.
- Produce a private histogram of stop classes and missing opcodes/PCs. Receipts
  contain no paths, media bytes or private identifiers.
- Add public synthetic fixtures for the classifier and sweep driver; keep real
  title receipts private.

### Phase D — Prioritized gap closure

- Fix the most frequent CPU/board/audio/video gaps first, with focused tests
  and the existing evidence style.
- For each admitted title, add a bounded route and a per-title status note:
  what loads, what boots, what is playable, what is rejected and why.
- Re-run the sweep after each batch; keep failed results.

### Phase E — Player release and handoff

- Interim player prereleases as fixes land, using the established Linux x86_64
  prerelease path.
- Official v0.4 release at milestone close through the existing `main` release
  pipeline, with known issues, supported-set guidance and per-title status.
- Keep Playstead and consumer handoff separate.

## Acceptance criteria (proposed)

1. The generic loader accepts a defined set of ordinary MVS ZIP layouts
   (split and merged) and rejects ambiguous, malformed, oversized or
   incomplete sets with actionable messages.
2. The native loader accepts variable role sizes within declared board
   capacities without changing the v1/v2/v3 contracts or the existing MSX/LB2
   evidence.
3. The sweep runs locally over a private title set and reports a reproducible
   stop class per title; the same input and build produce the same receipt.
4. At least one batch of titles reaches title or gameplay, with per-title
   evidence; titles that stop at a fault report the exact CPU/board context.
5. The MSX and LB2 routes do not regress.
6. No private media, paths or identifiers enter Git, public CI or public
   reports.
7. The official release is bound to the tested commit, artifacts and per-title
   status.

Exact title counts and route depths are targets to set after the first sweep,
not promises made before the evidence exists.

## Non-goals

- Full Neo Geo compatibility or every MVS title.
- Hardware accuracy, raster timing parity, or performance claims.
- AES/home-cartridge support, multi-slot, link play or peripherals beyond the
  admitted scope.
- Playstead integration or public ROM/BIOS distribution.
- Rewriting the YM2610 dependency (backlog 999.1).

## Risks and unknowns

- **Exact-size native validation.** The current loader requires exact role
  sizes. Generalizing it touches the media contract, state compatibility and
  board mapping; it is the largest architectural change.
- **Board capacities.** The MVS address map may not accept every set's program
  or sprite size without explicit bounds and rejection rules.
- **CPU coverage.** Many titles will boot and then fault on missing opcodes;
  the sweep will show the frequency, but each fix still needs tests.
- **Audio/video/protection.** Booting is not playing; sound and raster behavior
  may need separate bounded work.
- **BIOS variants.** The current BIOS is the Europe MVS set with SM1 and
  Y-zoom. Other BIOS variants are out of scope until separately admitted.
- **Private evidence.** The sweep needs private media and cannot run in public
  CI; the evidence workflow must keep that boundary.

## Sequencing and decision

The current v0.3 milestone (Phases 08–09, then 10) remains the active line. This
proposal changes the next-milestone priority from the current roadmap outline
(Playstead) to breadth. Recommended sequence:

1. Finish v0.3 Phase 09 Plan 09-05 and Phase 08's remaining publication item.
2. Cut the official v0.3 milestone release.
3. Start v0.4 with Phase A and a small sweep skeleton, then iterate Phases B–D
   with interim player prereleases.

If the owner prefers, Phase A (host-side generic classification and a dry-run
sweep against the current loader) can start in parallel with the v0.3 finish,
because it does not change the native contract until Phase B.

**Decision requested:** approve v0.4 scope and priority, and choose whether to
start Phase A now or after v0.3 closes.
