# Requirements: Glueyneo — v0.4 Broad MVS compatibility

**Defined:** 2026-12-12
**Core Value:** Trustworthy Neo Geo emulation that other software can embed easily.

## v0.4 Requirements

Requirements for the v0.4 milestone. Each maps to exactly one roadmap phase.

### Media and profiles

- [x] **MVS-01**: The generic variable-size MVS media profile admits ordinary program, sample and sprite role sizes within the MVS board capacities, with exact BIOS/fixed/audio-program/audio-BIOS/Y-zoom roles and verified manifests for Last Resort, Neo Bomberman and The Last Blade.
- [x] **MVS-02**: Ambiguous, conflicting or out-of-capacity media reject explicitly without mutating the live machine, and existing selected MSX and LB2 profiles remain accepted.

### Playable routes

- [x] **PLAY-03**: In actual RetroArch, Last Resort advances through a bounded boot/attract/start route to a controllable first playable state with coherent video and representative sound.
- [x] **PLAY-04**: In actual RetroArch, Neo Bomberman advances through a bounded boot/attract/start route to a controllable first playable state with coherent video and representative sound.

### CPU and board coverage

- [x] **CPU-01**: The owned CPU and board behavior required by the newly admitted titles (including the recorded `MOVEA.W`/`SUBA.L` coverage and the observed first-fault sites) is implemented, bounded and regression-tested.

### Regression and delivery

- [x] **REG-01**: The accepted Metal Slug X and Last Blade 2 routes, state/continuation contracts and per-instance isolation remain valid regression controls.
- [ ] **DEL-09**: An official v0.4 release publishes exact delivered artifacts (macOS arm64 player/core/info plus the existing platform packages) from the tested source, with anonymous-download verification and the bounded public-fixture route re-run against the delivered bytes.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Full roster/stage/game-library compatibility | v0.4 is bounded to the admitted titles and routes; broad compatibility remains unqualified. |
| Linux/Windows gameplay qualification | The qualified frontend remains macOS arm64 RetroArch 1.22.2; other platforms are delivered but not gameplay-qualified. |
| YM2610 C rewrite | Backlog 999.1; not a v0.4 prerequisite. |
| libfuturo adapter/registration implementation | The v0.3 provider handoff is the deliverable; the consumer work is separately scoped. |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| MVS-01 | Phase 11 | Complete |
| MVS-02 | Phase 11 | Complete |
| PLAY-03 | Phase 12 | Complete |
| PLAY-04 | Phase 13 | Complete |
| CPU-01 | Phase 14 | Complete |
| REG-01 | Phase 15 | Complete |
| DEL-09 | Phase 15 | Pending |

**Coverage:**
- v0.4 requirements: 7 total
- Mapped to phases: 7
- Unmapped: 0

---
*Requirements defined: 2026-12-12*
