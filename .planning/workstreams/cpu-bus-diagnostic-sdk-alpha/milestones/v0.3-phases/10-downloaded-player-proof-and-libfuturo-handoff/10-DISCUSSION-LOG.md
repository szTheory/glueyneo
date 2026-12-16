# Phase 10: Downloaded player proof and libfuturo handoff - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-12-12
**Phase:** 10-downloaded-player-proof-and-libfuturo-handoff
**Areas discussed:** Delivered artifact and platform, Private commercial-scope evidence, libfuturo handoff, Public-fixture route

---

## Delivered artifact and platform

| Option | Description | Selected |
|--------|-------------|----------|
| macOS arm64 artifact from the existing pipeline | Publish a clearly labeled player prerelease with macOS arm64 assets, download it anonymously, install per `INSTALL.md`, and run it under the already-qualified macOS RetroArch 1.22.2. Keeps the qualified platform and gives libfuturo a macOS artifact. | ✓ |
| Already-published Linux x86_64 artifact | Test the exact published Linux bytes in a Linux container with a Linux RetroArch. Most faithful to the current published artifact, but adds a new frontend/platform qualification and a display-less Linux setup. | |
| Build-tree macOS core route | Run the source-built macOS core and treat it as the delivered artifact. Rejected: the roadmap explicitly forbids substituting build-tree runs for delivered-artifact evidence. | |

**User's choice:** macOS arm64 artifact from the existing pipeline (auto-accepted under the user's standing "follow your recommendations" delegation).
**Notes:** The Linux x86_64 artifact remains the Steam Deck path; its download and installation identity is still verified, but Linux gameplay is not claimed here. This is a costly decision because it binds published artifact identities and a platform claim.

---

## Private commercial-scope evidence

| Option | Description | Selected |
|--------|-------------|----------|
| Bind retained Phase 08/09 receipts | Reference the existing source-bound private receipts by exact identity; do not republish private paths or captures. | ✓ |
| Re-run commercial media for Phase 10 | Re-acquire the private route under the Phase 10 source. Adds no new claim and risks new private evidence without a consumer. | |

**User's choice:** Bind retained Phase 08/09 receipts (decided autonomously — reversible and additive).

---

## libfuturo handoff

| Option | Description | Selected |
|--------|-------------|----------|
| New `docs/libfuturo-handoff.md` | Source-linked handoff doc pinned to libfuturo `3986194f`, mapping the current `lf_*` interface and naming required extensions. | ✓ |
| Extend an existing integration doc | Fold the handoff into `docs/testing.md` or `docs/first-play.md`. Mixes player and provider audiences. | |

**User's choice:** New `docs/libfuturo-handoff.md` (decided autonomously — a new doc is cheap to move or rename).

---

## Public-fixture route

| Option | Description | Selected |
|--------|-------------|----------|
| Existing public sound/save fixtures | Reuse the synthetic public guests and the documented ordinary Load Content route; record exact artifact/core/info/configuration/frontend identities. | ✓ |
| New Phase 10 fixture | Add another synthetic guest for the delivered-artifact route. Duplicates existing coverage. | |

**User's choice:** Existing public sound/save fixtures (decided autonomously — reuse is reversible and cheaper).

---

## Decided autonomously

[auto] [Handoff] — Q: "Where should the provider handoff live?" → Selected: "New docs/libfuturo-handoff.md linked from README and testing docs" (reversible technical — a new doc is additive and cheap to move or rename)
[auto] [Evidence] — Q: "Re-run commercial media for Phase 10?" → Selected: "No; bind the retained Phase 08/09 private receipts by identity" (reversible technical — the receipts already cover the admitted commercial scope)
[auto] [Release] — Q: "How to obtain the exact macOS artifact?" → Selected: "Publish a clearly labeled player prerelease from the existing pipeline, then download it anonymously" (reversible technical — the prerelease is disposable; the official v0.3 release reuses the same pipeline)
[auto] [Public-fixture route] — Q: "Which fixtures should the delivered-artifact route use?" → Selected: "Existing public sound/save fixtures" (reversible technical — reuse is cheaper and already qualified)

## Claude's Discretion

- Exact plan decomposition, the public-fixture route length, and the handoff document's section ordering.

## Deferred Ideas

- Actual libfuturo adapter/registration implementation, BIOS/multi-region load extension, input-port mapping, cadence and save-topology work, and paired launch/play/return acceptance.
- Linux RetroArch gameplay qualification of the delivered Linux artifact (Steam Deck path).
