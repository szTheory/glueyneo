---
gsd_state_version: "1.0"
milestone: v0.3
milestone_name: Ordinary ZIP play and Playstead readiness
status: planning
last_updated: "2026-10-30T18:01:40.342Z"
last_activity: 2026-10-30
progress:
  total_phases: 0
  completed_phases: 0
  total_plans: 0
  completed_plans: 0
  percent: 0
---

# Project State

## Project Reference

See shared [PROJECT.md](../../PROJECT.md), retained unchanged under the installed workstream closeout contract. This workstream's current state and [closeout](milestones/v0.2-CLOSEOUT.md) supersede its pre-archive routing for v0.2.

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** v0.3 ordinary ZIP/BIOS gaming, Last Blade 2 and Playstead readiness; proposed requirements awaiting confirmation.
**Last completed milestone:** v0.2 — Playable continuation and durable saves, `override_closeout`, 2026-10-30.

## Current Position

Phase: Not started (defining requirements)
Plan: —
Status: Defining requirements
Last activity: 2026-10-30 — Milestone v0.3 started

## Accepted Baseline Evidence and Limits

[Closeout](milestones/v0.2-CLOSEOUT.md), [audit](milestones/v0.2-MILESTONE-AUDIT.md), [requirements](milestones/v0.2-REQUIREMENTS.md), [archive index](milestones/README.md) and [pre-closeout state](milestones/v0.2-STATE.md) preserve scope, dispositions, failures and source identities. The [manifest](milestones/v0.2-ARCHIVE-MANIFEST.json) records moved-file hashes and the three files changed only by approved acknowledgment writers.

Public package v0.2.3 remains bound to `d030ad1125610fb80ed829bdb3157e589289b53b`. The local planning tag v0.2 identifies archival only. It does not publish private local history, rebuild or qualify current HEAD as that package. No tag push or release occurs in this initialization step. Future useful releases follow the existing authorized shipping/publication workflow. Native exchange remains one Darwin arm64 compiler pair; host persistence is the tested local Darwin/APFS process protocol; frontend behavior is pinned RetroArch 1.22.2 macOS arm64. Physical power loss, broad hardware/game/platform behavior and performance remain unqualified. Unknown original-silicon saved PC and the historical v0.1 overrides remain unknown/explicit.

## Accumulated Baseline Context

Full decisions and resolved blockers are retained in the [pre-closeout state](milestones/v0.2-STATE.md) and unchanged phase evidence. Do not reopen settled checks without affected source/input/environment/criteria changes or a concrete regression. Guest snapshots rewind SRAM; native ACK ownership does not. Native ordered persistence and frontend raw SAVE_RAM have separate contracts. No new runtime defect or required human evidence blocks this completed bounded milestone.

## Retained Deferred Items

Phase 07 WR-01: pre-existing `validate_case_record` boolean-as-integer scalar validation, deferred with source-base proof in `07-REVIEW-DISPOSITION.md`. Completion-tool warnings misread verification command strings as file paths; all referenced files exist, as recorded in `07-COMPLETION-NOTES.md`.

User accepted all six milestone-audit dispositions on 2026-10-25; original findings are preserved. Zero scanner acknowledgment markers were needed. [Detailed dispositions](milestones/v0.1-CLOSEOUT.md#debt-disposition).

| Category | Item | Status | Deferred At | Milestone |
|----------|------|--------|-------------|-----------|
| uat_gaps | 05/05-UAT-RECONCILIATION.md | unknown | 2026-10-30 | v0.2 |
| deferred_items | 05/deferred-items.md: Deferred Items  - 2026-10-26: CMake configure emits the pre-existing nonfatal warning `planning_security_register_consistency not registered: .planning/workstreams/first-playable-game does not exist`. This is outside Plan 05-01's scope and was left unchanged.  - 2026-10-27 verification: The standalone release-wide `python3 tools/public_content.py --json build/phase05-verification-public-content.json` exits 2 with `rights-path-set`: `docs/rights-inventory.md` has not yet admitted eleven Phase 05 source paths (public_save_guest.c and the ten save harness/test files). No inventoried path is absent. The current phase-specific `tests/fixture/rights-manifest.json` closure passes 139 rights assertions and binds all 20 implementation/assertion inputs. Reconcile the release-wide source inventory in **Phase 07 / DEL-06**, before publication of the new source/package; this is not a public-content pass or a rights waiver. Preserve the failed local JSON. No publication occurs in this verification step. A limited scan of the six new/edited verification-planning files reports zero content findings, without claiming repository-wide or history coverage. | acknowledged | 2026-10-30 | v0.2 |
| deferred_items | 07/deferred-items.md: Broad save-doc provenance reconciliation  - **Found during:** Phase 07 Plan 05, Task 07-05-02. - **Observation:** `tools/verify_sdk.py::_portable_save_docs_counts()` stops in `verify_save_fixture_rights()` because the Phase 06 rights manifest's immutable source fingerprints do not match current first-party files. The required Phase 07-05 CMake test registration makes the manifest's `CMakeLists.txt` row stale; temporarily rebinding that row exposed an already-stale `include/glueyneo/glueyneo.h` fingerprint as the next mismatch. - **Handling:** Kept the broad validator failure visible and left the cross-phase rights manifest unchanged. The focused `check_save_contract_docs()` owner check and frontend documentation check pass for this plan. Reconcile the full first-party rights inventory before the 07-07 publication checks; do not treat this as a new package, state, or host-support result. - **Resolution (2026-10-28):** Refreshed current first-party fingerprints and source revisions without exemptions. The exact deferred command, `python3 tools/verify_sdk.py --suite save`, passed at source `dea230a6`: 7/7 save CTests, 2,182 assertions, 881 contract assertions, and 19 regenerated Darwin documentation observations with 1,308 assertions. Its observed current save source identity is `004106918669b66db881d97bc86c1823556e1e02c4e535d4f3160013ddcf7976`. The prior accepted `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd` identity remains in Phase 05 validation, review, summary, and evidence records; it is not relabeled as current. **Active status: resolved.** | acknowledged | 2026-10-30 | v0.2 |
| deferred_items | 07/deferred-items.md: Source archive rights-path inventory  - **Found during:** Phase 07 Plan 06, Task 07-06-01. - **Observation:** The extracted source archive built offline; the documented static/shared example routes passed 28 commands, 12 result records, and 143 assertions; the packaged SDK closure, relocated consumers, and SDK archive content scan passed. The source archive content scan fails with `rights-path-set`: `release archive contains unknown or missing fixture/dependency paths`. - **Handling:** Kept `public_content.scan_archive()` fail-closed and did not edit or synthesize rights records. The source-package inventory reconciliation belongs to 07-07; public publication remains blocked until that plan provides affirmative current-source rights closure. - **Resolution (2026-10-28):** Recomputed the full current candidate set as 114 paths and added the 19 absent first-party rows with exact current digests, ancestor source revisions, affirmative MIT records, and `LICENSE` notice. The final rerun `python3 tests/consumers/test_release_consumer.py` passed 22/22, including source archive and SDK archive content checks; `tests/workflow/test_public_content.py` passed 27/27, and `python3 tools/verify_playable.py --check-docs` passed. The 07-06 failure remains preserved above and in its SUMMARY. **Active status: resolved for this source identity.** | acknowledged | 2026-10-30 | v0.2 |
| deferred_items | 07/deferred-items.md: Final sanitized source and history refresh  - **Found during:** Phase 07 Plan 07, Task 07-07-01. - **Observation:** `python3 tools/verify_sdk.py --suite public-content` and a direct `tools/public_content.py --history-revision HEAD` scan both failed closed with `history-total-limit`: reachable local history exceeds the scanner's 512 MiB aggregate-byte bound. Neither report found a content finding before the bound was reached. Local refs and the limit remain unchanged. - **Handling:** The current source tree and actual source/SDK archive scans pass. 07-08 must scan the exact isolated sanitized intended-publication revision, supplied logs, and final source/SDK archives after its last source edits, recording the revision and denominators. Do not expand scanner bounds, prune local refs, or publish private local history. **Historical status: pending 07-08 at discovery.**  - **Resolution (2026-10-30 reconciliation):** Executed 07-08 and the immutable `07-DELIVERY-RECEIPT.json` bind the selected sanitized public source `d030ad1125610fb80ed829bdb3157e589289b53b`, public-ref scan and source/SDK archives. UAT rows 19/20 plus resolved G-07-2 distinguish current local rights closure from immutable publication. The local all-ref history-limit failure remains retained and is not relabeled as passed. **Active status: resolved for the recorded intended-publication identity.** No repeat full-history campaign. | acknowledged | 2026-10-30 | v0.2 |
| milestone_audit | AUD-01 frozen trace prose | Deferred; existing correction retained | 2026-10-25 | v0.1 |
| milestone_audit | AUD-02 null evidence rows | Reconciled by Phase 07 / EVID-06 | 2026-10-25 | v0.1 |
| milestone_audit | AUD-03 sanitizer static-package linkage | Reconciled by Phase 07 / BUILD-05 | 2026-10-25 | v0.1 |
| milestone_audit | AUD-04 runner labels | Reconciled by Phase 07 / DEL-06 receipt evidence | 2026-10-25 | v0.1 |
| milestone_audit | AUD-05 summary metadata | Reconciled; historical omission retained | 2026-10-25 | v0.1 |
| milestone_audit | AUD-06 stale phase/source identities | Explicit archival override | 2026-10-25 | v0.1 |


## Current Workflow Handoff — v0.3 Initialization

Active command: `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`.

The owner approved ordinary ZIP/BIOS loading for personal RetroArch gaming as
priority, then Playstead. Last Blade 2 is the explicit second commercial target;
Metal Slug X is the accepted baseline. Do not silently replace the selected new
title or gate first useful play on a collection workbench or complete library.

The installed `state.milestone-switch` started **v0.3 — Ordinary ZIP play and
Playstead readiness**, resetting frontmatter and current position together.
Outgoing version was read as v0.2 before the switch; scoped `phases.clear` with
that archive version cleared zero directories. v0.2 remains complete and
archived; final completed phase/plan was 07 / 07-09. No new phase/plan allocated.
Shared PROJECT.md was excluded from milestone writes by the installed manifest;
its Evolution section already exists. Use this workstream for current scope.

[REQUIREMENTS.md](REQUIREMENTS.md) contains 12 proposed, unchecked requirements.
They await the workflow's requirements confirmation. [ROADMAP.md](ROADMAP.md)
records the selected direction and proposed delivery order, not allocated
execution phases. [PRODUCT-ROADMAP.md](PRODUCT-ROADMAP.md) owns rolling horizons,
preferred follow-on, alternatives and promotion triggers. Three focused
upstream reports own design evidence:

- [ZIP/profile discovery](../../preparation/2026-10-30-zip-profile-discovery.md)
- [Delivery/Playstead discovery](../../preparation/2026-10-30-player-delivery-host-discovery.md)
- [Independent gaming-scope review](../../preparation/2026-10-30-gaming-scope-review.md)

The earlier Muhtari research, original proposal, fresh release/core download
check and feedback are source provenance. The user has since supplied a media
folder and selected gaming-first scope; earlier absent-folder/unselected-scope
statements must not be used as current routing. The
[methodology](../../METHODOLOGY.md#player-feedback-sibling-lessons-and-rolling-direction)
retains the user's plain feedback, early delivery and rolling-roadmap preferences.

## Current Prerequisites and Unknowns

The supplied folder reference and private Last Blade 2 feedback are only in
ignored `build/player-feedback/2026-10-30-input.json`. Last Blade 2 failed to
load in the user's RetroArch; read-only directory metadata is available, but
payload integrity, exact launched core and precise frontend rejection are
unverified. Source confirms direct ordinary ZIP loading is absent and MSX is
the only admitted commercial machine. No Last Blade 2 gameplay occurred.

The supplied board archive lacks SM1 required by the current accepted sound
baseline. Preserve that media prerequisite; do not download, synthesize or
silently substitute firmware. Additional title execution is not accepted until
matching inputs or separately evidenced hardware/reset behavior exist. Exact
new-profile behavior, first unsupported guest event, memory peak and actual
match output remain unknown. These are not reasons to weaken existing gates.

A fresh earlier download placed public v0.2.3's macOS arm64 core in ignored
`build/player-release-v0.2.3/glueyneo_libretro.dylib`, with its public digest and
local metadata check in `download-check.json`; no actual frontend/game ran in
that check. The [release check](../../preparation/2026-10-30-release-player-path-check.md)
retains public download/member identities if build output is later deleted.
No new release was created. Current source and immutable public v0.2.3 differ.

Actual Playstead implementation stays a separately scoped consumer project.
Current inspection found relevant dirty host/adapter files; recheck them before
implementation or pinning. This repository supplies the working core-side
handoff and must not call it actual Playstead acceptance. The performance seed
was considered but is not promoted to a speculative optimization project;
revisit on a concrete gaming/pacing failure.

## Next Action and Resume

**Next command:** `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha` resumes
at requirements confirmation. Show the saved 12 requirements and obtain approval
or adjustments. After confirmation, invoke the installed roadmapper contract
using these scoped paths, map each requirement exactly once, continue numbering
after 07, preserve early usable releases/docs and present the roadmap for its
own approval. Do not start discuss/plan/execute before that gate.

No implementation, game, frontend, build/test, hosted workflow or release
campaign ran in this discovery step. The three researchers completed; no
unfinished agent work remains. Independent requirements/technical review and
fresh document/source-reference/content checks are recorded in the
[initialization validation note](../../preparation/2026-10-30-gaming-initialization-validation.md).
Context can be cleared after these artifacts are saved: the next decision and
command are in this file and the requirements. Keep the private feedback and
older baseline evidence locally; a fresh clone loses ignored media references,
raw acceptance outputs and the downloaded convenience core.

Prior research handoff commits are `1042a764`, `bf9772ec`, `4a454cf3` and
`689d2e48`; these are provenance, not public revisions. Existing user edits to
root config/preparation, deleted root HANDOFF.json and untracked older sibling
notes/checkpoints remain outside this work. No public push or sibling mutation.

This initialization's saved local commit is titled
`docs: scope v0.3 ordinary ZIP gaming requirements`; resolve its exact revision
from Git history. The persisted `.planning/.gsd-ws-arg` remains untracked until
the workflow's roadmap-commit cleanup; it is part of this unfinished step.
