# Phase 11: Generic MVS media admission and verified manifests - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-12-14
**Phase:** 11-generic-mvs-media-admission-and-verified-manifests
**Areas discussed:** Media contract and state identity

---

## Media contract and state identity

| Option | Description | Selected |
|--------|-------------|----------|
| Keep committed limits | Program 1..5 MiB even, samples ≤16 MiB, sprites ≤48 MiB, exact BIOS/fixed/audio/zoom. Matches the MVS address windows and the three admitted sets; already documented and tested. | ✓ |
| Tighten to admitted sets | Cap variable roles at the largest of Last Resort / Neo Bomberman / The Last Blade. Rejects any future larger set until separately admitted. | |
| Widen to absolute ceiling | Allow all three variable roles up to the 48 MiB per-region / 64 MiB total ceiling. More permissive, but admits unvalidated layouts. | |

**User's choice:** Keep committed limits
**Notes:** Accepted the recommendation; the committed limits remain the public media contract.

| Option | Description | Selected |
|--------|-------------|----------|
| Share V1 with MSX | Generic sets use state configuration 2. State still binds the media image digest, so a save from another title is rejected. | ✓ |
| Add generic configuration | Introduce a distinct generic state configuration, adding a new persisted contract and re-proving work. | |

**User's choice:** Share V1 with MSX
**Notes:** Accepted the recommendation; no new persisted state identity is introduced.

---

## Decided autonomously

- [Evidence] — Q: "Synthetic fixtures only, or also the private real archives?" → Selected: "Both — keep the public synthetic contract tests and add a local import of the three private sets with path-free receipts" (reversible technical — decided autonomously: additive local evidence with no public contract change)
- [Evidence location] — Q: "Where do private real-set receipts live?" → Selected: "Ignored `build/phase11/`, path-free, consistent with prior phases" (reversible technical — decided autonomously: ignored output can be deleted and regenerated)
- [Tooling] — Q: "Add a new sweep harness now?" → Selected: "No — use the existing `mvs_importer --selected` per set; the sweep is a later-milestone item" (reversible technical — decided autonomously: no new code and the roadmap does not allocate a sweep to this phase)
- [Docs] — Q: "Name all five verified sets in the player message and error docs?" → Selected: "Yes — already updated in `0c4e968f`" (reversible technical — decided autonomously: wording only)
- [Scope] — Q: "Is The Last Blade playable route part of Phase 11?" → Selected: "No — manifest admission only; LR/NB routes are Phases 12–13, `lastblad` route deferred" (reversible technical — decided autonomously: a scope note with no code impact)
- [Tests] — Q: "Where do generic-profile contract tests live?" → Selected: "Existing `tests/mvs/test_mvs.c` plus CTest `mvs_generic_profile_contract`" (reversible technical — decided autonomously: follows the existing media/LB2 contract pattern)
- [Rejection] — Q: "What happens when one archive holds more than one complete verified set?" → Selected: "Stable `ambiguous` rejection independent of ZIP order, no output, live machine untouched" (reversible technical — decided autonomously: already implemented and tested; a local change if revisited)

---

## Claude's Discretion

None.

## Deferred Ideas

- Batch compatibility sweep over the private corpus (proposal Phase C) — not allocated to v0.4 by the roadmap.
- A playable route for The Last Blade (`lastblad`) — admission only in v0.4.
- Deferred corpus titles (`mslug3`, `garou`, `sengoku3`, `lbowling`) remain unsupported-set rejections outside v0.4.
