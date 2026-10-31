---
gsd_state_version: "1.0"
milestone: v0.3
milestone_name: Ordinary ZIP play and Playstead readiness
current_phase: 08
current_phase_name: ZIP and BIOS first play
status: blocked
stopped_at: Plan 08-09 tests pass with injected services, but the real CLI service path is missing; 08-06-02 remains under GUIHOLD
last_updated: "2026-10-31T14:41:12Z"
last_activity: 2026-10-31
last_activity_desc: Plan 08-09 two-child recovery tests pass, but the CLI has no real service factory and still reports unknown; Plan 08-10 is complete and GUI qualification remains held
state_head: d17f8a01ce9acf6c926274ec991a070d59e1410c
progress:
  total_phases: 3
  completed_phases: 0
  total_plans: 13
  completed_plans: 8
  percent: 0
---

# Project State

## Project Reference

See shared [PROJECT.md](../../PROJECT.md), retained unchanged under the installed workstream closeout contract. This workstream's current state and [closeout](milestones/v0.2-CLOSEOUT.md) supersede its pre-archive routing for v0.2.

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 08 — ZIP and BIOS first play
**Last completed milestone:** v0.2 — Playable continuation and durable saves, `override_closeout`, 2026-10-30.

## Current Position

Phase: 08 (ZIP and BIOS first play) — INCOMPLETE
Last finished plan: 08-10 gap closure is complete; Plan 08-09 is paused before summary because its real CLI recovery-service path is missing; 08-06-02 remains unfinished
Status: Eight of thirteen plan IDs complete; Plan 08-09's two-child implementation/tests pass with injected services but the CLI still reports unknown, Plan 08-06 remains under GUIHOLD, and all six requirements are Pending
Last activity: 2026-10-31 — Plan 08-09's production-wiring blocker and selected recovery design are saved in [08-09-CHECKPOINT.md](phases/08-zip-and-bios-first-play/08-09-CHECKPOINT.md)

Progress: [░░░░░░░░░░] 0%

## Performance Metrics

Current milestone: 13 plans allocated; Plans 01–05, 07, 08, and gap plan 10 complete; Plan 06 partial under GUIHOLD; Plan 09 has committed implementation/tests but no summary because the CLI recovery service is missing; Plans 11–13 remain blocked by Plan 09.
Plan 08-10 took at least 16 minutes from its first task commit through final verification; earlier preparation was not timed. Broader velocity is not established. Phase 09–10 plan counts remain TBD.
Historical metrics and accepted evidence remain in the v0.1/v0.2 archives.
**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 08 P01 | 19min | 3 tasks | 10 files |
| Phase 08 P02 | 90min+ (first recorded task commit to closeout; exact start timer unavailable) | 2 tasks | 10 files |
| Phase 08 P03 | 36min+ | 2 tasks | 8 files |
| Phase 08 P04 | 21min | 2 tasks | 6 files |
| Phase 08 P05 | 19m | 2 tasks | 11 files |
| Phase 08 P06 | 67min | 1/2 tasks complete; Task 2 unfinished/GUIHOLD | 6 files |
| Phase 08 P07 | 16min | 2 tasks | 10 files |
| Phase 08 P08 | 63min | 3 tasks | 15 files |
| Phase 08 P10 | 16min+ | 2 tasks | 4 files |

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
unverified. Phase 08 implements direct ordinary ZIP loading for the selected MSX profile;
MSX remains the only admitted commercial machine. No Last Blade 2 gameplay occurred.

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
explicitly resumes them. Independent review and final non-GUI checks are finished. The ignored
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

**Current execute handoff (2026-10-31):** Plan 08-10 is complete and committed.
Its identity/install interruption evidence and private player archive
finalization do not qualify actual gameplay or publication. Plan 08-09 Task 1
and its two-child Task 2 implementation/tests are committed, and the focused and
full Plan 08-09 test suites pass. However, the CLI supplies no production
recovery services, so the exact 08-06 command still reports recovery unknown.
The existing runner reaps its child before returning; closing this gap needs a
new owned frontend lifecycle path. Plan 08-09 has no SUMMARY and remains
incomplete. Plan 08-06 Task 2 remains under GUIHOLD, Plans 08-11 through 08-13
are blocked by Plan 08-09, and all six Phase 08 requirements remain Pending.

Next, run `$gsd-plan-phase 08 --gaps --ws cpu-bus-diagnostic-sdk-alpha` to scope
the missing production CLI lifecycle adapter against
[08-09-CHECKPOINT.md](phases/08-zip-and-bios-first-play/08-09-CHECKPOINT.md).
Do not rerun phase execution until the plan/scope is updated; task commits exist
without an 08-09 summary. This planning step does not authorize GUI
launch/input/focus actions, publication, phase-level verification, or advancing
to Phase 09. Keep GUIHOLD and the selected two-child same-run design intact.
Retain existing ignored evidence and unrelated pre-existing edits.

The original non-GUI execution, fixes, recurring checks and independent repair
reviews are finished at source `05e8211c`. Plan 08-10 was subsequently executed
at `e53394d4`; its result is in [08-10-SUMMARY.md](phases/08-zip-and-bios-first-play/08-10-SUMMARY.md). Read
[execution validation](phases/08-zip-and-bios-first-play/08-EXECUTION-VALIDATION.md)
for exact source-bound outcomes, failed attempts, resource costs and essential
ignored evidence. [Goal verification](phases/08-zip-and-bios-first-play/08-VERIFICATION.md)
records the earlier phase verdict. Of the original eight plans, 01–05, 07 and
08 are complete and Plan 06 is partial at 1/2 tasks. Gap plan 08-10 is complete;
08-09 has passing injected-service implementation/tests but lacks production
CLI wiring and a summary; 08-11 through 08-13 remain dependency-gated, and the
total counter is 8/13. Phase 08 is unchecked and all six requirements remain
Pending.

The current source/rights, CI policy, public content, recurring frontend, save,
affected ASan/UBSan, real extracted source/SDK/player consumer and documentation
checks pass. Independent security rechecks close all 24 threats without accepted
risk. The cumulative code repair review has four findings fixed and WR-02
explicitly deferred as unfinished work.

WR-02 still needs a real visible-notification/retry/sentinel evidence producer
bound to the same frontend/input/configuration identities within 08-06-02. The
qualifier currently emits unknown, so merely retrying cannot complete it.
Actual ZIP scene/sound/memory and error/retry/sentinel acceptance remain
unknown after the potentially interfered run. Matching established inputs
exist and managed host preflights passed; do not request firmware or revive the
obsolete sandbox-denial blocker.

Plan 08-10 closes the goal assessment's missing identity/info interruption
test. Five descriptor-less prohibitions still need explicit verification-tier
and enforcement disposition in the remaining gap plans; these are automation
tasks, not manual-test requests or accepted passes.

**GUIHOLD remains active.** No actual frontend launch, keyboard/mouse posting
or focus change may resume until the user explicitly resumes GUI testing.
Future actual work must coordinate foreground use, rerun bounded host
preflights, refresh current identities and use only the accepted baseline pair.
Callback/log-only output or an unbound witness cannot prove visible
notification. Shipping/publication and anonymous published-download proof are
a separate unstarted workflow; DEL-07 remains Pending.

The concrete next command is:

`$gsd-plan-phase 08 --gaps --ws cpu-bus-diagnostic-sdk-alpha`

It scopes the missing real CLI recovery-service path before Plan 08-09 can be
completed. It does not start GUI tests, phase-level verification, separate
shipping, or Phase 09. No action is required to keep GUI tests held.

At the prior gap-planning handoff, checks confirmed the then-current reports,
eight original plans/summaries, read-only installed routing and essential
ignored files. The owner accepted `gaps_found` and routed to Phase 08 gap
planning; its scoped read-only initialization resolved this workstream. Saved check receipt:
`build/phase08-final-closure/handoff-checks.json`. Context can be cleared in this checkout. Retain the private manifest
and accepted inputs, Phase 06/07 contracts, incomplete ZIP receipt,
interruption classification, host preflight records and final gate logs listed
in execution validation. A fresh clone or deleted local/build output loses
ignored private evidence; do not replace it with tracked synthetic summaries.

Unrelated config/preparation edits, HANDOFF deletion and older untracked notes
remain untouched and outside execution commits. No branch switch, public push,
release or sibling-project edit occurred.

## Session Continuity

Current handoff: Plan 08-10 is complete. Plan 08-09's two-child implementation
and injected-service tests pass, but the production CLI service path is missing
and no SUMMARY exists. The user/model next runs the named gaps planning command
above to scope the owned frontend lifecycle adapter. Phase 08 remains
incomplete; GUIHOLD and the separate shipping boundary remain active. No
phase-level verification is authorized by this plan. Context may be cleared in
this checkout after preserving the ignored evidence noted below.

Last session: 2026-10-31T14:41:12Z
Stopped at: Plan 08-09 production CLI recovery-service blocker; Plan 08-06 GUIHOLD active
Resume file: phases/08-zip-and-bios-first-play/08-09-CHECKPOINT.md
Next actor: user starts gaps-only planning to scope production CLI lifecycle integration; no GUI action until explicit resume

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

- WR-02 actual-notification/retry/sentinel producer is unfinished within 08-06-02; the qualifier cannot produce a bound passing notification observation yet.
- Plan 08-06 actual ZIP acceptance remains blocked/incomplete at 1/2 tasks. Host preflights pass, but the latest run is potentially interfered after foreground loss; keep all actual claims unknown. The user-selected GUIHOLD remains active until explicit resume. No firmware or permission request is needed.


**Execution handoff supersession (2026-10-31):** Earlier notes saying ZIP loading
is absent, SM1 missing, host preflight unavailable, parent review pending or
Plan 08 public work unstarted are historical. The current position, execution
validation and goal report above control routing. GUIHOLD, unfinished WR-02,
private acceptance unknowns and separate publication remain current.
