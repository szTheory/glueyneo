---
gsd_state_version: "1.0"
milestone: v0.3
milestone_name: Ordinary ZIP play and Playstead readiness
current_phase: 08
current_phase_name: ZIP and BIOS first play
status: executing
stopped_at: GUIHOLD during 08-06-02; parent review pending
last_updated: "2026-10-31T02:17:14Z"
last_activity: 2026-10-31
last_activity_desc: 08-06 ZIP run inconclusive after foreground loss; owned-child RSS instrumentation committed; GUIHOLD active and parent review pending
state_head: 151ce6d044a9c242bb2a4fd93b82ccf284a3dc4c
progress:
  total_phases: 3
  completed_phases: 0
  total_plans: 8
  completed_plans: 7
  percent: 0
---

# Project State

## Project Reference

See shared [PROJECT.md](../../PROJECT.md), retained unchanged under the installed workstream closeout contract. This workstream's current state and [closeout](milestones/v0.2-CLOSEOUT.md) supersede its pre-archive routing for v0.2.

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 08 — ZIP and BIOS first play
**Last completed milestone:** v0.2 — Playable continuation and durable saves, `override_closeout`, 2026-10-30.

## Current Position

Phase: 08 (ZIP and BIOS first play) — EXECUTING
Plan: 8 of 8
Status: Plans 01–05, 07, and 08 complete; Phase 08 incomplete; Plan 08-06 actual run inconclusive and GUIHOLD active; parent review pending
Last activity: 2026-10-31 — Plan 08-06 actual ZIP attempt classified as potentially interfered; GUIHOLD saved

Progress: [░░░░░░░░░░] 0%

## Performance Metrics

Current milestone: 8 plans allocated; Plans 01–05, 07, and 08 complete, Plan 06 partial/host-blocked; eighteen tasks in seven waves.
Plan 08-08 duration recorded; broader velocity is not established. Phase 09–10 plan counts remain TBD.
Historical metrics and accepted evidence remain in the v0.1/v0.2 archives.
**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 08 P01 | 19min | 3 tasks | 10 files |
| Phase 08 P02 | 90min+ (first recorded task commit to closeout; exact start timer unavailable) | 2 tasks | 10 files |
| Phase 08 P03 | 36min+ | 2 tasks | 8 files |
| Phase 08 P04 | 21min | 2 tasks | 6 files |
| Phase 08 P05 | 19m | 2 tasks | 11 files |
| Phase 08 P06 | 67min | 1/2 tasks complete; Task 2 host-blocked | 6 files |
| Phase 08 P07 | 16min | 2 tasks | 10 files |
| Phase 08 P08 | 63min | 3 tasks | 15 files |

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


## Historical Handoff — v0.3 Initialization (superseded for routing)

Completed command: `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`.

The owner approved ordinary ZIP/BIOS loading for personal RetroArch gaming as
priority, then Playstead. Last Blade 2 is the explicit second commercial target;
Metal Slug X is the accepted baseline. Do not silently replace the selected new
title or gate first useful play on a collection workbench or complete library.

The installed `state.milestone-switch` started **v0.3 — Ordinary ZIP play and
Playstead readiness**, resetting frontmatter and current position together.
Outgoing version was read as v0.2 before the switch; scoped `phases.clear` with
that archive version cleared zero directories. v0.2 remains complete and
archived; final completed phase/plan was 07 / 07-09. Three v0.3 roadmap phases
are now approved (08–10); no phase directories, plans or implementation exist.
Shared PROJECT.md was excluded from milestone writes by the installed manifest;
its Evolution section already exists. Use this workstream for current scope.

[REQUIREMENTS.md](REQUIREMENTS.md) contains 12 user-approved, unchecked
requirements, confirmed 2026-10-30 and saved at local commit `054d9a27`.
[ROADMAP.md](ROADMAP.md) was approved on 2026-10-30 and allocates
all 12 requirements exactly once: Phase 08 ZIP/BIOS first play (6), Phase 09
Last Blade 2 and safe progress (4), Phase 10 downloaded-player proof and
Playstead provider handoff (2). No phase is approved as complete or started.
Phase 08 includes real MSX ZIP/BIOS play, useful matched artifacts/metadata,
first-play docs and an early qualifying release at a separately invoked
shipping boundary. Phase 09 owns the final both-games layout requirement;
Phase 10's full delivered-byte evidence cannot postpone first useful gaming.
Preserve earlier contracts as later phases extend them; final ownership does
not duplicate requirement allocation. [PRODUCT-ROADMAP.md](PRODUCT-ROADMAP.md) owns rolling horizons,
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

**Phase 08 Plan 06 execution correction (2026-10-31):** The exact already-
accepted Phase 06 baseline pair contains the pinned main BIOS, SM1, and zoom
roles; it remains the only source for this ZIP attempt. Do not ask for or
acquire more firmware. The host preflights now pass in the managed host
context; the earlier sandbox-false result remains preserved and is superseded
for current routing.

The post-fix actual ZIP attempt reached RetroArch, then timed out waiting for
sampled video after foreground ownership was lost. The runner issued no pause
action; retained observations show only the scheduled coin/start/release
inputs and a neutral final guest mask. The child was still alive at the fault
snapshot, was cleaned up through its owned-process cleanup path, and a fresh
exact process check found no RetroArch process afterward. The user's observed
pause may have involved external interaction, so this attempt is potentially
interfered and is not evidence of a native/core fault. Its scene, sound,
notification, retry/sentinel, and actual memory outcomes remain unknown.
Keep Plan 06 blocked at 1/2 tasks, the plan counter at 7/8, and all six Phase
08 requirements Pending.

**Active GUIHOLD:** The user explicitly chose to hold GUI tests. No frontend
launch, keyboard/mouse posting, or focus changes are authorized until the user
explicitly resumes them. The parent continues independent review. The ignored
interruption classification is in `build/phase08-06/08-06-02-interrupted-attempt-*.json`;
the new runner receipt is under `local/qualification/phase08-zip-<attempt>.json`.

The selected Last Blade 2 payload integrity, exact launched core and precise
frontend rejection remain unverified. No Last Blade 2 gameplay occurred. Exact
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

Plan 08-06 public implementation and regression evidence are complete. Its
private actual ZIP task remains incomplete after a potentially interfered
attempt. The user-selected GUIHOLD is active until the user explicitly resumes
GUI testing; do not run frontend, keyboard, mouse, or focus actions during the
hold. Parent review and independent non-GUI validation can proceed. Phase 08
remains incomplete, and Plan 08-06 must not be counted complete.

Read [08-PLANNING-VALIDATION.md](phases/08-zip-and-bios-first-play/08-PLANNING-VALIDATION.md)
for the checked handoff, [08-PLAN-CHECK.md](phases/08-zip-and-bios-first-play/08-PLAN-CHECK.md)
for initial failures and the independent final pass, and
[08-VALIDATION.md](phases/08-zip-and-bios-first-play/08-VALIDATION.md) for task,
source, edge and threat coverage. The context/research/patterns and all eight
plans are saved in that directory. Planning covers all six requirements and
all twenty decisions; none is accepted as implemented.

Plans 01–05 are ordered. Wave 6 has 06 (private actual ZIP scene) and 07
(player package), with distinct build directories. Plan 08 closes public
source/rights/CI checks. Plan 06 has matching established media, but host
keyboard posting and process enumeration block actual acceptance; public
source work remains independent. Keep the exact finite scene and failure
controls, no input substitution/search or GNMV-only ZIP acceptance. All six
requirements stay Pending through execute under the
explicit per-plan completion contract; task 08-01-03 produces its executable
reconcile/check guard before summary bookkeeping. Phase verification may
accept evidence-backed IDs later; DEL-07 remains Pending until separate
shipping proves publication and anonymous downloads. No false whole-phase
pass or publication prerequisite circularity.

Planning ran artifact/schema/structure/coverage/content/consistency checks and
read-only ZIP central-directory preflight, not builds, tests, gameplay,
frontend, hosted CI or release campaigns. Plan 06 later verified the exact
accepted baseline roles and public synthetic tests. Managed host preflights
passed; the actual route stopped inconclusively after foreground loss. Actual
scene, VFS/notification behavior, retry/sentinel behavior and memory high-water
remain unknown. Current-source RSS instrumentation is committed but has not
been measured in an accepted actual run.
Five bespoke prohibitions and one unclassified edge remain flagged for later
evidence.

Context can be cleared in this checkout after the saved handoff checks.
Retain ignored private feedback, earlier downloaded core/receipt and prior
accepted local evidence plus the preserved host preflight records, the
interrupted-attempt receipt under `build/phase08-06/`, and the fresh incomplete
ZIP report under `local/qualification/phase08-zip-<attempt>.json`. A fresh clone/deleted build
output loses those local inputs; temporary orchestration probes are
reproducible and not resume inputs. Plans 07 and 08 are already complete. No
firmware request is needed. Do not perform any GUI action while GUIHOLD is
active. If the user explicitly resumes GUI testing, coordinate with the parent,
recheck host preflights, refresh current code/core/importer/frontend/configuration
identities, and use the same accepted baseline pair. Do not relabel the
incomplete receipt as a pass.

The validation-strategy commit is `3e815f39`; the plan commit is `93187e54`, titled
`docs(08): create phase plan` and the handoff commit
`docs(state): save phase 08 planning handoff`. Existing config/preparation
edits, HANDOFF deletion and older untracked notes/checkpoints remain outside
these commits. No branch switch, public push or sibling-project edit.

## Session Continuity

Last session: 2026-10-31T02:17:14Z
Stopped at: GUIHOLD during 08-06-02; parent review pending
Resume file: None. The user must explicitly resume GUI tests before any launch, input, or focus action.

## Decisions

- [Phase 08 planning]: Eight plans independently checked; explicit evidence-based completion guard prevents private or unpublished claims from summary-only completion. Exact next command is execute-phase above; preserve separate named boundaries.
- [Phase 08 historical discussion]: Discussion complete: all relevant decisions delegated, researched and independently reviewed; use phases/08-zip-and-bios-first-play/08-CONTEXT.md as the decision contract and 08-DISCUSSION-VALIDATION.md as the checked handoff. Reuse the existing bounded parser/zlib at the host seam, deterministic system-first BIOS, whole-ZIP frontend loading, stable normalized identity, actionable errors, small matched player archive and proportional automated/private actual-frontend evidence. Phase 08 remains incomplete; no plan completed, last executed plan is archived 07-09. ZIP loading is not implemented and missing SM1 still blocks its affected private sound-ready claim. Context can be cleared after saved checks pass; retain ignored private feedback and earlier downloaded core/receipt. Next is $gsd-plan-phase 08 --ws cpu-bus-diagnostic-sdk-alpha; stop before execution/shipping or Phase 09. Context commit title: docs(08): capture phase context; state commit title: docs(state): record phase 08 context session. Earlier initialization routing is historical, not current. Existing unrelated user edits/older checkpoints are outside this work.
- **Execution supersession (2026-10-30):** The historical planning note that SM1 was missing is superseded for the existing MSX baseline: its exact accepted input pair contains the pinned roles. Plan 08-06's actual attempt instead stopped before launch because macOS event posting and process enumeration were unavailable. See [Current Prerequisites and Unknowns](#current-prerequisites-and-unknowns); do not request firmware or retry before the host preflight succeeds.
- **GUIHOLD (2026-10-31):** Managed host preflights passed, but the post-fix actual ZIP run timed out after foreground ownership was lost; possible user interaction makes the evidence inconclusive. The owned child was cleaned up and no RetroArch process remains. The user explicitly selected GUIHOLD; no GUI/input/focus actions until explicit user resume. See the current prerequisites and ignored interruption receipt.
- [Phase 08]: Keep archive parsing and pinned zlib in a private host target; native runtime targets remain independent.
- [Phase 08]: Refuse ZIP data descriptors and validate full structure before selected-member policy; half-open touching extents remain valid.
- [Phase 08]: Plan coverage does not complete Phase 08 requirements; shipping evidence remains a separate operation.
- [Phase 08]: Selected ZIP imports require validated Europe BIOS, SM1 audio BIOS, and Y-zoom data; legacy normalized formats retain their contracts.
- [Phase 08]: Synthetic identity and allocation instrumentation remain private to test builds; production still checks pinned payload identities.
- [Phase 08]: Keep sanitizer assertions and timeouts unchanged; separate the expensive diagnostic workloads across existing CTest modes.
- [Phase 08]: Resolve system neogeo.zip before the actual content-parent candidate; stop on present invalid or unreadable firmware.
- [Phase 08]: Keep legacy negotiated-memory and bounded fullpath content routes when optional frontend callbacks are unsupported.
- [Phase 08]: Compile synthetic ZIP identity metadata only in private test targets; production uses pinned real identity checks.
- [Phase 08]: 08-04: Libretro load errors prefer negotiated extended notifications, then ordinary messages, with fixed error logging retained.
- [Phase 08]: 08-04: Native rejected replacement preserves live ownership; frontend replacement can fail after unload and cannot resurrect the prior machine.
- [Phase 08]: 08-05: Join the manifest version to an exact Git or explicit source ID; mark Gitless development unknown.
- [Phase 08]: 08-05: neogeo.zip is optional for diagnostic and self-contained GNMV formats, but raw MVS ZIP requires all three selected firmware/board roles.
- [Phase 08]: 08-05: Distinguish source-level ZIP recognition from private-media acceptance, release availability, and gameplay claims.
- [Phase 08]: Current release manifests use schema v2; schema v1 historical inventories remain verifiable.
- [Phase 08]: Player staging binds bytes and runtime consumer proof to exact source identity; publication remains separate.
- [Phase 08]: Plan 08-06 summary frontmatter is blocked so installed progress tooling excludes its partial run; the task-level evidence remains one complete and one blocked, with plan acceptance incomplete.

### Blockers

- Plan 08-06 actual ZIP acceptance remains blocked/incomplete at 1/2 tasks. Host preflights pass, but the latest run is potentially interfered after foreground loss; keep all actual claims unknown. The user-selected GUIHOLD remains active until explicit resume. No firmware or permission request is needed.
