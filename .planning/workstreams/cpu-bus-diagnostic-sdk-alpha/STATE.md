---
gsd_state_version: "1.0"
milestone: v0.2
milestone_name: Playable continuation and durable saves
current_phase: "07"
status: "Awaiting next milestone"
stopped_at: v0.2 archived — user/model boundary before new milestone
last_updated: "2026-10-30T17:17:46.166657+00:00"
last_activity: 2026-10-30
last_activity_desc: v0.2 archived with approved debt and five scanner acknowledgments
state_head: c9ebd6b6ea2ec71f3b41188f44b1d99130e3826b
progress:
  total_phases: 4
  completed_phases: 4
  total_plans: 29
  completed_plans: 29
  percent: 100
---

# Project State

## Project Reference

See shared [PROJECT.md](../../PROJECT.md), retained unchanged under the installed workstream closeout contract. This workstream's current state and [closeout](milestones/v0.2-CLOSEOUT.md) supersede its pre-archive routing for v0.2.

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Next-milestone scoping: commercial-game spot-checking and core-side Playstead readiness; researched proposal awaiting approval.
**Last completed milestone:** v0.2 — Playable continuation and durable saves, `override_closeout`, 2026-10-30.

## Current Position

Phase: 07 complete; all four v0.2 phases archived
Plan: 07-09 was the final executed plan; all 29 plans / 63 tasks complete
Status: Milestone closed; no next milestone, phase or requirements started

All 16 requirements and four current goal/UAT completion gates passed before archival. Zero required human checks. The user selected option 1: close and archive with disclosed debt. Ten nonblocking audit items are accepted for deferral. Five open-artifact scanner entries were acknowledged through the installed CLI; zero prior acknowledgments were carried forward. No failed phase gate or incomplete requirement was overridden.

## Evidence and Limits

[Closeout](milestones/v0.2-CLOSEOUT.md), [audit](milestones/v0.2-MILESTONE-AUDIT.md), [requirements](milestones/v0.2-REQUIREMENTS.md), [archive index](milestones/README.md) and [pre-closeout state](milestones/v0.2-STATE.md) preserve scope, dispositions, failures and source identities. The [manifest](milestones/v0.2-ARCHIVE-MANIFEST.json) records moved-file hashes and the three files changed only by approved acknowledgment writers.

Public package v0.2.3 remains bound to `d030ad1125610fb80ed829bdb3157e589289b53b`. The local planning tag v0.2 identifies archival only. It does not publish private local history, rebuild or qualify current HEAD as that package. No tag push or new release is authorized. Native exchange remains one Darwin arm64 compiler pair; host persistence is the tested local Darwin/APFS process protocol; frontend behavior is pinned RetroArch 1.22.2 macOS arm64. Physical power loss, broad hardware/game/platform behavior and performance remain unqualified. Unknown original-silicon saved PC and the historical v0.1 overrides remain unknown/explicit.

## Accumulated Context

Full decisions and resolved blockers are retained in the [pre-closeout state](milestones/v0.2-STATE.md) and unchanged phase evidence. Do not reopen settled checks without affected source/input/environment/criteria changes or a concrete regression. Guest snapshots rewind SRAM; native ACK ownership does not. Native ordered persistence and frontend raw SAVE_RAM have separate contracts. No new runtime defect or required human evidence blocks this completed bounded milestone.

## Deferred Items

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


## Previous Workflow Handoff — v0.2 Closeout

Completed: `$gsd-complete-milestone v0.2 --ws cpu-bus-diagnostic-sdk-alpha`. All four phases are complete; final executed plan 07-09. Archives and compact routing are saved in this workstream; detailed archival verification and independent review are recorded in the closeout. Shared PROJECT.md is deliberately unchanged by the workstream manifest; use the archive index to resolve its pre-move phase/audit links. The safety archive commit is durable; all 226 archive hashes and both requirements copies were verified from Git before removing active REQUIREMENTS.md. The final removal commit and local planning tag identify the completed closeout.

**Next command:** `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`. It selects fresh scope, then defines requirements and roadmap. No next version/phase is allocated here. Continue phase numbering after 07; the older interactive tracer/First Playable Game work already completed separately. Candidates are evidence-led hardware expansion, a real shared-host consumer, or measured performance work; none is selected.

The saved-file/hash/navigation and read-only next-init checks pass, and independent archive review has no actionable findings. Context can be cleared in this checkout; the closeout records exact checks and limitations. Keep ignored `build/milestone-v0.2-closeout-2026-10-30/`, `build/phase04-refresh-*`, `build/phase04-resumption/`, `build/phase05-resume-*`, `build/phase06-resumption-2026-10-30/`, `build/phase07-resumption-2026-10-30/`, `build/phase07-uat-reconciliation-2026-10-30/` and the prior frontend/private evidence referenced by phase reports. A fresh clone or deleted build output loses raw local evidence. The next command's installed initialization is read-only and resolves this workstream with zero active phase directories. Its latest-completed milestone field is null because that installed helper reads the shared root ledger; the workstream MILESTONES.md explicitly records v0.2. Read the scoped ledger directly on resume; no next workflow is started here.

Existing user edits to config/preparation, deleted root HANDOFF.json and untracked sibling archive checkpoints remain outside these commits. No emulator, GUI/private-scene, sanitizer, hosted CI, physical-loss, release or public download campaign ran for archival.

## Current Workflow Handoff — Next-milestone Scoping, 2026-10-30

Active command: `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`.
The owner requested commercial-game RetroArch spot checks, brief voluntary play
feedback, read-only Muhtari lessons and a rolling view of future milestones.
Three parallel research reports and the synthesized
[milestone recommendation](../../preparation/2026-10-30-player-first-milestone-recommendation.md)
save the direction, exact evidence, alternatives and pending scope decision.
The new [methodology section](../../METHODOLOGY.md#player-feedback-sibling-lessons-and-rolling-direction)
preserves the user's working preferences.

Recommended proposal: planning **v0.3 — Commercial-game spot-checking and host
readiness**. First make the current Metal Slug X path easy to try, inspect the
owner-supplied media layout privately, choose a small useful profile cohort,
repair its selected gaps, and deliver a short truthful README and core-side
Playstead handoff. Exact titles and format scope follow inventory; the owner
subsequently supplied a private folder (see feedback below). Actual Playstead source changes remain outside this
repository's authorization. New requirements, milestone switch and phase
allocation have not happened. Phase 07 / Plan 07-09 remain the last completed
phase/plan; v0.2 remains complete and archived.

**Next command:** `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha` resumes
this scope discussion from the saved proposal. Obtain milestone-summary approval
or adjustments, then define requirements and a roadmap continuing after 07.
Do not start discuss/plan/execute or interpret optional play as mandatory UAT.
The current read-only installed initialization resolves this workstream and
reports zero active phase directories; its shared-ledger latest-completed field
is null, so continue to use the scoped ledger for v0.2 closure.

No emulator/frontend/private-media, benchmark, build/test, hosted CI or release
campaign ran for this research. Read-only GitHub triage found no open issues and
one old unmerged/nonmergeable PR; its disposition is linked in the proposal and
is not current gameplay truth. No sibling files were changed. Research and
handoff document checks and independent review are recorded in the proposal's
validation section. Existing user edits remain outside this work.

Context can be cleared in this checkout after this handoff is saved. No new
runtime evidence or private input was created by the research; retain the older
local acceptance outputs listed in the previous handoff. Resume from the saved
proposal rather than repeating sibling research or the completed v0.2 campaigns.

Research and durable instructions are saved in local commit `1042a764`
(`docs: research player-first Neo Geo milestone direction`); no public push.

Follow-up scope steering: the owner wants the existing core usable now and the
GitHub release/download/install/play pathways exercised early. Do not defer
first play until broad compatibility work. The
[release/player-path check](../../preparation/2026-10-30-release-player-path-check.md)
records live v0.2.3 publication, successful latest CI/release statuses and a
fresh verified downloaded macOS core at ignored
`build/player-release-v0.2.3/glueyneo_libretro.dylib`. Its dynamic-load/metadata
probe passed; no RetroArch session, game or CI/release campaign ran. The core
can be installed manually through RetroArch; playing still needs prepared
content from the subsequently supplied media folder. Fold release-to-player usability
into the pending milestone summary/requirements. The scope checkpoint and next
GSD command above remain current.

Latest player feedback: the owner tried The Last Blade 2 in RetroArch and it
failed to load. Scoped read-only inspection of the supplied directory found
159 top-level ZIPs and a readable `lastbld2.zip` directory. No payload integrity
or runtime test was performed. Source confirms direct multi-ROM ZIP loading is
absent and the machine accepts only the MSX profile; Last Blade 2 is outside
that contract even after hypothetical archive conversion. No actual frontend
error log/core identity was captured, so the precise host rejection stage is
unverified. Treat ordinary ZIP/set loading and a second real profile as useful
next-scope candidates, not a diagnosed Last Blade 2 CPU/rendering fault.
The supplied absolute path and detailed local feedback are saved only in ignored
`build/player-feedback/2026-10-30-input.json`; do not rediscover media disk-wide
or publish that private record. Prior research's absent-folder statements are
historical. The milestone remains in scoping; no new execution phase started.
