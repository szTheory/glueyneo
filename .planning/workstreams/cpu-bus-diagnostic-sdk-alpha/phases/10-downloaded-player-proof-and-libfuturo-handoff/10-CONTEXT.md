# Phase 10: Downloaded player proof and libfuturo handoff - Context

**Gathered:** 2026-12-12
**Status:** Ready for planning

<domain>
## Phase Boundary

Phase 10 proves the exact delivered player artifact route end to end — release acquisition, anonymous download verification, installation, and actual RetroArch public-fixture startup, delivered input, audio, progress and orderly exit — and supplies a source-linked core-side handoff for a libfuturo integrator. It does not add libfuturo adapter/registration code, extend the libfuturo interface itself, or claim commercial-media or Linux gameplay acceptance beyond the explicitly bound private evidence and the exercised macOS arm64 profile.

</domain>

<decisions>
## Implementation Decisions

### Delivered artifact and platform
- Prove DEL-08 with the exact macOS arm64 player artifact produced by the existing release pipeline and published as a clearly labeled player prerelease, downloaded anonymously, verified against `SHA256SUMS`, installed per `INSTALL.md`, and run under the already-qualified macOS arm64 RetroArch 1.22.2. The Linux x86_64 player artifact remains the Steam Deck path; its download and installation identity is verified, but Linux RetroArch gameplay is not claimed in this phase. — **Reversibility:** costly — the proof binds published artifact identities and a platform claim; changing the platform later requires a new qualification campaign and a new published artifact, not a local edit.

### Private commercial-scope evidence
- Bind the retained Phase 08/09 private commercial-media receipts by exact source, configuration and artifact identity and reference them from the phase report. Do not republish private identities, paths or captures, and do not substitute public-fixture results for the private scope. Unavailable outcomes stay explicit.

### libfuturo handoff
- Add `docs/libfuturo-handoff.md`, linked from `README.md` and the existing integration/testing docs, pinned to libfuturo revision `3986194f` and the current `lf_*` interface. Map artifact acquisition and layout, content and BIOS loading, inputs, errors, lifecycle, cadence and progress/save policies; name the required libfuturo-side extensions (BIOS slot, multi-region media, input ports, cadence, save topology) and scope adapter/registration and paired launch/play/return acceptance as separately scoped consumer work.

### Public-fixture route
- Use the existing public sound/save guest fixtures and the documented ordinary Load Content route; record exact delivered-artifact, core/info, configuration and frontend identities. Do not use build-tree cores or dynamic-link metadata as a substitute for delivered-artifact startup.

### Decided autonomously
- [Handoff] Q: "Where should the provider handoff live?" → Selected: "New docs/libfuturo-handoff.md linked from README and testing docs" — a new doc is additive and cheap to move or rename.
- [Evidence] Q: "Re-run commercial media for Phase 10?" → Selected: "No; bind the retained Phase 08/09 private receipts by identity" — the receipts already cover the admitted commercial scope and a re-run adds no new claim.
- [Release] Q: "How to obtain the exact macOS artifact?" → Selected: "Publish a clearly labeled player prerelease from the existing pipeline, then download it anonymously" — the prerelease is disposable and the official v0.3 release reuses the same tested pipeline.

### Claude's Discretion
- Exact plan decomposition, the public-fixture route length, and the handoff document's section ordering.

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `.github/workflows/release.yml` builds and stages player/sdk/source archives per platform; `tools/release_manifest.py` owns archive identities.
- `tools/verify_playable.py --check-docs` and `tools/verify_sdk.py --suite frontend` provide the public docs and frontend gates.
- `tests/libretro/retroarch_smoke.py` and `tests/libretro/test_retroarch_smoke.py` provide the qualified macOS RetroArch route harness.
- Phase 08/09 private receipts under `local/qualification/phase09/` and `build/phase08-*` are the retained commercial-scope evidence.

### Established Patterns
- Public fixture evidence uses synthetic guests only; private media stays outside Git and CI.
- Release claims bind exact commit, artifact, configuration and input identities; prereleases are labeled clearly.
- Phase docs distinguish public-fixture, private-media and consumer claims.

### Integration Points
- `docs/libfuturo-handoff.md` links from `README.md` and the testing/integration docs.
- The release pipeline's macOS arm64 player artifact is the DEL-08 subject; the Linux x86_64 artifact is the Deck path.
- libfuturo `include/libfuturo/libfuturo.h` at `3986194f` is the interface to map.

</code_context>

<specifics>
## Specific Ideas

- The handoff should state plainly that the current libfuturo interface carries one in-memory content span and no BIOS slot, so BIOS/multi-region loading, input ports, cadence and save topology are extensions, not existing behavior.
- The DEL-08 report should separate three evidence classes: public-fixture delivered-artifact route (fresh evidence), private commercial-scope evidence (bound by reference), and unverified or unavailable outcomes.

</specifics>

<deferred>
## Deferred Ideas

- Actual libfuturo adapter/registration implementation, BIOS/multi-region load extension, input-port mapping, cadence and save-topology work, and paired launch/play/return acceptance belong to a separately scoped libfuturo step.
- Linux RetroArch gameplay qualification of the delivered Linux artifact remains the Steam Deck path, not a Phase 10 claim.

</deferred>
