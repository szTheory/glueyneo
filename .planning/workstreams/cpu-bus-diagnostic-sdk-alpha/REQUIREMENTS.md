# Requirements: Glueyneo

**Planning milestone:** v0.3 — Ordinary ZIP play and libfuturo readiness
**Defined:** 2026-10-30
**Status:** All 12 requirements approved by the user on 2026-10-30; execution roadmap approved on the same date. Phase 08 original non-GUI implementation and Plan 08-10 are complete; the production CLI recovery replan is checked. Actual ZIP acceptance, all six Phase 08 requirement admissions and publication remain Pending.
**Core Value:** Trustworthy Neo Geo emulation that other software can embed easily.

## Scope and provenance

The owner selected ordinary ZIP/BIOS loading for personal RetroArch gaming as
the immediate priority, then a libfuturo consumer handoff; Playstead remains a
longer-term consumer target. Their attempted Last Blade 2 load is
the motivating failure. This supersedes the earlier generic spot-check/cohort
proposal: **Last Blade 2 is the second target**, with Metal Slug X as the existing
baseline, rather than an interchangeable easier game or a whole-library promise.
No manual GNMV conversion is part of the ordinary player's happy path.

The [ZIP/profile discovery](../../preparation/2026-10-30-zip-profile-discovery.md),
[delivery/host discovery](../../preparation/2026-10-30-player-delivery-host-discovery.md)
and [independent scope review](../../preparation/2026-10-30-gaming-scope-review.md)
record source references, alternatives, adversarial findings and unknowns.
[Earlier Muhtari lessons](../../preparation/2026-10-30-player-first-milestone-recommendation.md)
remain provenance; this file owns the approved current scope. The
[rolling product roadmap](PRODUCT-ROADMAP.md) owns directional horizons.

Here, **v1 Requirements** means this milestone's deliverable, not a stable 1.0
API. Planning version v0.3 is independent of public package semver. Existing
IDs are not recycled: DOC continues after 03, DEL after 06, FRONT after 03 and
STATE after 04. Previous acceptance identities remain in the v0.1/v0.2 archives.

## v1 Requirements

### Ordinary game loading

- [x] **LOAD-01**: A RetroArch player can select an admitted game ZIP through normal Load Content and reach the matching native machine without extracting ROM chips or manually generating a GNMV bundle.
- [x] **LOAD-02**: A player can use the selected Metal Slug X and Last Blade 2 ZIP layouts, including verified renamed members and unambiguous extra revisions in merged archives, without renaming or rebuilding those archives.
- [x] **LOAD-03**: A player can supply the admitted board/BIOS files in documented RetroArch locations and have them found and validated deterministically, with a clear missing-member or incompatible-firmware message when they cannot be used.
- [x] **LOAD-04**: A player receives an actionable explanation of malformed/oversized archives, unknown or ambiguous sets, missing dependencies and first runtime faults; rejected native replacements preserve the loaded machine, while a failed frontend load permits a subsequent valid load without modifying existing saved progress or input archives.

### Useful single-player gaming

- [x] **PLAY-01**: A player can use the ordinary ZIP path for the existing selected Metal Slug X opening scenario with the accepted movement, actions, scrolling/composition and representative sound preserved.
- [x] **PLAY-02**: A player can use the admitted Last Blade 2 set in actual RetroArch, advance through title/start and character selection into an active match, and use P1 movement and attacks with coherent video and representative sound.

### Safe progress and compatibility

- [x] **FRONT-04**: A Last Blade 2 player can save and restore a supported game position through actual RetroArch, including a fresh process, with subsequent guest/video/audio/time behavior matching the declared continuation policy.
- [x] **STATE-05**: A host can identify the newly admitted board/media/configuration and its separate state, replay, save and ABI compatibility, reject incompatible restoration without mutation, and retain the accepted existing-profile loading and progress contracts.

### Usable releases and integration

- [x] **DEL-07**: A player can obtain a source-bound release containing the correct platform core and matching RetroArch core information, identify its release/source relationship, and install it without building the SDK.
- [x] **DEL-08**: A maintainer can reproduce the release-to-download-to-install-to-RetroArch path using the exact delivered artifacts, with public-fixture startup/input/audio/progress/exit evidence and separately bound private evidence for the admitted commercial loading scope.
- [x] **DOC-04**: A player can follow a short current README and linked first-play guide to install the core, place BIOS files, load a supported ZIP, use controls, distinguish SRAM from states, and recover from common failures.
- [x] **HOST-01**: A libfuturo integrator can use a source-linked core-side handoff covering artifact acquisition, content/BIOS loading, inputs, errors, lifecycle, cadence and progress/save policies, mapped onto libfuturo's `lf_*` interface, with the required libfuturo-side contract extensions and adapter/registration work identified explicitly; libretro remains the working near-term path.

## Acceptance interpretation

- The first useful slice must deliver ordinary ZIP/BIOS loading for the existing
  supported title, with install instructions and useful artifacts. Do not wait
  for Last Blade 2 completion or a final release phase to make that usable.
  Useful qualifying releases follow the existing protected route at the
  appropriate shipping step; initialization does not publish or auto-chain.
- LOAD-01/02 cover bounded ZIP32 stored/DEFLATE inputs and the admitted sets'
  actual documented layouts. Metadata and verified payload identities select
  the right profile; a basename, extension, size or central-directory CRC alone
  does not establish correct media. Ambiguity rejects explicitly. The host
  must deliver the whole multi-ROM archive; advertising `zip` alone is insufficient.
  Unsupported archive features remain named refusals. Universal clone/parent
  resolution is not required unless one of these exact target sets needs it.
  Keep the existing GNFX public-fixture and GNMV in-memory/content-loading routes
  explicitly covered by regressions. Frontend content switching may unload a
  prior machine before loading another; native atomic replacement does not
  promise the frontend can restore an instance it already destroyed.
- LOAD-03 initially retains the admitted MVS board/BIOS choice. Prefer the
  frontend system directory, with a documented bounded content-parent fallback
  where available. Do not silently change BIOS/platform, synthesize firmware,
  search the disk recursively or download missing inputs. Planning recorded
  the supplied board archive as lacking SM1. Phase 08 Plan 06 later checked the
  exact already-accepted Phase 06 baseline pair and found its pinned main BIOS,
  SM1, and zoom roles present; the explicit supplied folder may still be
  incomplete. Managed host preflights subsequently passed and the actual ZIP attempt
  reached RetroArch, then lost foreground ownership and timed out. That run is
  inconclusive; explicit GUIHOLD remains until user resume. The production CLI
  recovery-service gap is planned in 08-09-03. Do not request or acquire more
  firmware, repeat held GUI activity or treat injected tests as actual acceptance. Missing media is not a
  runtime defect or pass.
- Pinned public metadata supports an ordinary-board Last Blade 2 hypothesis,
  not a gameplay result. PLAY-02 requires a genuine profile, correct region
  extents/resource accounting, conditional board/protection dispatch and the
  required CPU/video/audio behavior. It may not execute through a mislabeled
  MSX profile. Exact supplied payload integrity is still unverified. Choose
  precise bounded match checkpoints during phase discussion; full-game
  completion, every fighter/stage and original-silicon accuracy are not implied.
  If the chosen title needs a materially larger scope, surface the concrete
  blocker and options rather than silently substituting another title.
- New profile/media capacities must be reflected coherently in normalizers,
  public resource bounds, native ownership, audio/video paths, state inventory
  and frontend serialization capacity. Preserve per-instance isolation and
  rejected-import atomicity. Do not change a compatibility ID merely because
  it is convenient, relabel old snapshots or disable state support to hide gaps.
- FRONT-04 retains historical-SRAM versus preserve-current-SRAM distinctions.
  Native receipt ownership and frontend raw SAVE_RAM are different contracts.
  Existing snapshot and durable-save regressions remain relevant; a new native
  format, durable-save system, host-disk guarantee or ABI break is not assumed.
  State restore is not a commercial game's own save-game feature.
- Use focused boundary/seam/guest regressions, public synthetic ZIP/BIOS
  fixtures and an actual installed frontend where its claim requires it.
  Retain meaningful wrong/released-input and fault controls. Reuse existing
  CI/release consumers and measure added cost before expanding hosted work.
  Missing display/input access remains explicitly unverified, not a pass.
- DEL-07/08 preserve exact intended-publication source, rights, notices,
  protected current-revision checks, staged complete manifests, isolated
  downloaded consumers and anonymous published-download verification. A small
  player archive versus clearer SDK extraction is a downstream design choice;
  another installer/service or duplicated release pipeline is not required.
  Platform claims name the actually exercised profiles; RetroArch acceptance
  starts with the existing macOS arm64 environment, not a new broad host matrix.
- A dynamic-link metadata probe does not establish RetroArch startup or game
  play. Public fixture evidence does not qualify commercial bytes. Keep private
  media, absolute locations, payload identities, saves, captures and raw outputs
  outside Git/public CI. Plain optional play reports are welcome; agents own
  reproduction and regression work. No recurring owner UAT or labeling tasks.
- HOST-01 is a provider deliverable. The current libfuturo interface carries one
  in-memory content span and no BIOS slot, so the handoff must map Glueyneo's
  BIOS/multi-region media, input ports, cadence and save topology onto `lf_*`
  and name the libfuturo-side contract extensions it requires. Actual libfuturo
  adapter/registration, player/focus/device ownership and launch/play/progress/
  return acceptance belong to a separately scoped libfuturo step. A handoff or
  direct RetroArch run cannot be reported as actual libfuturo support.

## Future Requirements

- A real libfuturo consumer can launch these exact artifacts and supported
  content, deliver controls, use a declared progress policy and return cleanly
  to the library, proved with paired source/config/artifact evidence.
- More selected titles/board families, P2 controls, alternate BIOS/AES and
  additional actual frontend platforms follow concrete gaming needs.
- Representative performance/pacing work is promoted by a reproduced symptom
  or a host requirement. The retained host-contention seed remains directional;
  it is not a speculative QoS/threading project or an unchanged campaign.

## Out of Scope

| Feature | Reason |
|---|---|
| Whole collection support or a compatibility percentage | The supplied folder is an input pool; only two selected profiles are scoped. |
| Universal merged/split/clones, ZIP64, 7z, `.neo` or arbitrary BIOS modes | Format/board families add independent obligations; add only if a selected target demonstrably requires them. |
| Full-game completion or universal hardware fidelity | Bounded meaningful play is the measurable next result. |
| New GUI, collection workbench or generic launcher framework | RetroArch is already installed; setup must lead quickly to play. |
| Actual libfuturo source changes or native host implementation here | Consumer project ownership and a separate workflow boundary remain. |
| P2 controls, memory cards, broad AES/protection/raster/peripheral families | Separate user-visible capabilities beyond the initial single-player targets. |
| Browser, AI/TAS, speculative optimization or dependency rewrite | They do not address the observed ZIP-loading failure. |
| Firmware/game distribution or automatic acquisition | Inputs remain privately supplied; metadata does not confer distribution rights. |

## Traceability

Requirements were confirmed on 2026-10-30. The [execution roadmap](ROADMAP.md)
maps every requirement to exactly one final owning phase, continuing after
archived Phase 07. At approval on 2026-10-30, all requirements were pending
implementation. Phase 08 has thirteen allocated plans, eight complete. Revised 08-09 and
08-13 pass independent planning review; 08-06 actual acceptance is held and
the remaining four gap plans are uncompleted. STATE-05 is complete on the native
compatibility, safe-restore, and retained-profile evidence in Phase 09 Plan 09-02;
FRONT-04 remains pending actual RetroArch fresh-process acceptance and both SRAM
policies in Plan 09-05. Plan 09-03 is complete for offline implementation only;
09-04's offline docs/validator work cannot fulfill actual acceptance. This
sequencing clarification changes no requirement wording or status.

Superseded 2026-12-12: all three v0.3 phases are complete. The final settled-source
Phase 09 campaign, Phase 10 delivered-artifact proof and the traceability table
below record 12/12 requirements Complete.

Phase 08 includes the working Metal Slug X archive layout, useful installable
artifacts and player instructions immediately. Phase 09 owns final acceptance
of both games' selected layouts. Later extension of Phase 08's loading/error,
metadata and documentation contracts is a delivery seam, not duplicate
allocation. Phase 10's full delivered-byte proof does not delay the early
qualifying release at a separately invoked Phase 08 shipping boundary.

| Requirement | Phase | Status |
|---|---|---|
| LOAD-01 | Phase 08 | Complete |
| LOAD-02 | Phase 09 | Complete |
| LOAD-03 | Phase 08 | Complete |
| LOAD-04 | Phase 08 | Complete |
| PLAY-01 | Phase 08 | Complete |
| PLAY-02 | Phase 09 | Complete |
| FRONT-04 | Phase 09 | Complete |
| STATE-05 | Phase 09 | Complete |
| DEL-07 | Phase 08 | Complete |
| DEL-08 | Phase 10 | Complete |
| DOC-04 | Phase 08 | Complete |
| HOST-01 | Phase 10 | Complete |

**Coverage:** 12/12 approved current requirements allocated exactly once; zero
unmapped or duplicate requirements. Requirements and roadmap approval are
complete; no implementation or phase acceptance is claimed.

---
*Last updated: 2026-12-11; Phase 10/HOST-01 retargeted from Playstead to libfuturo. Original approval: 2026-10-30.*
