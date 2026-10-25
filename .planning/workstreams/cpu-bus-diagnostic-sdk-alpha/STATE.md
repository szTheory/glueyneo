---
gsd_state_version: "1.0"
milestone: v0.1
milestone_name: CPU/bus diagnostic SDK alpha
current_phase: 03
current_phase_name: Distributable release qualification
status: executing
stopped_at: "Plan03-05 Task2: PR11 CLI/native-retry repair CI; partial draft seeded"
last_updated: "2026-10-25T17:09:37Z"
last_activity: 2026-10-25
last_activity_desc: "AllplatformSDKbuildspass;PR11 fixesCLI seam/native retries;29controls pass;heldpartialdraftready"
state_head: c4b291ce6d5476e10e1a244971f611ebd5b6d470
progress:
  total_phases: 3
  completed_phases: 2
  total_plans: 40
  completed_plans: 38
  percent: 67
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-10-25)

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 03 — Distributable release qualification
**Current milestone:** v0.1 — CPU/bus diagnostic SDK alpha

## Current Position

Phase: 03 (Distributable release qualification) — EXECUTING
Plan: 5 of 5
Status: Plan 03-05 Task 2 is actively resumed under approved PROJECT-D-50. PR #5 merged through native auto-merge at d1faa998 after exact-head required checks; actual effective App-token scope and post-job revocation were observed. Actual release qualification remains in progress. Phase 03 is incomplete; its last whole-phase verdict is historical gaps_found (13/20), not a current release verdict.
Last activity: 2026-10-25 — Protected PRs #5–#8/#10 and version PR #4 merged with exact-head review/CI. Windows packaging workspace privacy is resolved by cf45f630 (CI40212662345, 11/11 Windows archive tests). Run40213095675 built all3 SDKs but failed the snapshot-wrapper/validator CLI seam before upload. PR11 final head3bf54467ccf5924ebd1a2ac0df11a43095981876 fixes that seam and native-retry artifact naming/empty upload behavior; 29 controls and exact review pass, CI40214837045 pending. The unpublished v0.2.0 draft now has one source archive seeded from verified/scanned CI bytes (asset675620178). Next: protected merge PR11, held partial-draft recovery, native staging rerun, downloaded checks; then first publication from a fixed patch source with matching workflow tree. Nothing is published and Phase03 remains incomplete.

Progress: [███████░░░] 67% (two of three phases complete)

Phase 01 passed its fresh whole-phase verifier at source revision `09476ed57ee29c0798f8be8f082e05ad73776e3b`: 10/10 must-haves, zero behavior-unverified items, zero overrides, and no human verification required. The report freshly ran 41 bounded native assertions plus cold-process, inventory, and contract-boundary checks; historical lanes and UAT rows were not replayed. It admits the owned backend for the exact bounded diagnostic subset. The candidate-level receipt remains `unqualified`, and original-silicon saved-PC behavior remains unknown.

Phase 01 has 29 plan summaries, of which 28 are execution-complete. Plan 01-17 remains an answered, incomplete hardware-evidence checkpoint; that unknown hardware question is outside the admitted candidate capability. Preserve the historical summaries, receipt, seals, source collection and all UAT rows. Do not repeat Plan 01-29, the fresh verifier, the finite silicon search, or conversational UAT.

The GSD completion transaction updated the active phase and requirements after the report was written. The subsequent edits changed planning status and the documentation-route regression; that focused regression now passes 8/8. No runtime implementation or CPU acceptance evidence changed. Retain `01-VERIFICATION.md` as the point-in-time verdict and do not rerun it just to refresh administrative fingerprints. Installed `query verification.status` reports the fingerprint as stale and suggests `$gsd-execute-phase 01`; this is the known administrative-fingerprint routing problem, not a new acceptance gap. Do not follow that stale route. Phase 02 passed whole-phase verification (5/5 roadmap truths) and its automated UAT; the runner output/recovery item is backed by current relocated-consumer, schema/path/privacy, malformed-media recovery, and documentation assertions. The source-bound aggregate records 63 lane executions and 1,154,987 assertions with no failed lanes. WR-01 and WR-02 remain disclosed warnings; WR-03 is fixed. Per PROJECT-D-45 and METHODOLOGY.md, do not reopen this UAT absent a relevant source or acceptance-criteria change. The frozen candidate contract checker reproduces its pre-admission gate only at the recorded pre-closeout revision; it is not a current phase router.

## Performance Metrics

**Velocity:**

- Total plans in phase: 29; execution-complete: 28; Plan 01-17 remains at its answered checkpoint; Plans 01-28 and 01-29 are executed
- Average recorded duration: 44.2min across 28 execution-complete plans
- Total recorded execution time: 1,237min across 28 execution-complete plans; exact owned-core active effort/churn remain in experiments/owned_cpu/budget-ledger.json

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01 | 28 completed + 01-17 checkpoint | 1,237min | 44.2min |
| 02 | 6 | - | - |

**Recent Trend:**

- Last 5 plans with execution metrics: 01-25, 01-26, 01-27, 01-28, 01-29
- Trend: Not established

**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 01 P01 | 84min | 2 tasks | 73 files |
| Phase 01 P02 | 21min | 2 tasks | 28 files |
| Phase 01 P03 | 22min | 2 tasks | 28 files |
| Phase 01 P04 | 31min | 2 tasks | 13 files |
| Phase 01 P05 | 10min | 3 tasks | 8 files |
| Phase 01 P06 | 5min | 1 tasks | 4 files |
| Phase 01 P07 | 56min | 3 tasks | 9 files |
| Phase 01 P08 | 43min | 2 tasks | 11 files |
| Phase 01 P09 | 59min | 2 tasks | 14 files |
| Phase 01 P10 | 37min | 2 tasks | 10 files |
| Phase 01 P11 | 79min | 2 tasks | 11 files |
| Phase 01 P12 | 119min | 4 tasks | 8 files |
| Phase 01 P13 | 23min | 3 tasks | 9 files |
| Phase 01 P14 | 30min | 3 tasks | 7 files |
| Phase 01 P15 | 12min | 2 tasks | 2 files |
| Phase 01 P16 | 15min | 3 tasks | 5 files |
| Phase 01 P18 | 13min | 2 tasks | 10 files |
| Phase 01 P19 | 18min | 3 tasks | 8 files |
| Phase 01 P20 | 6min | 2 tasks | 4 files |
| Phase 01 P21 | 22min | 3 tasks | 5 files |
| Phase 01 P22 | 23min | 2 tasks | 7 files |
| Phase 01 P23 | 44min | 2 tasks | 6 files |
| Phase 01 P24 | 196min | 2 tasks | 7 files |
| Phase 01 P25 | 79min | 3 tasks | 10 files |
| Phase 01 P26 | 6min | 2 tasks | 3 files |
| Phase 01 P27 | 110min | 3 tasks | 8 files |
| Phase 01 P28 | 6min | 2 tasks | 7 files |
| Phase 01 P29 | 73min | 2 tasks | 11 files |
| Phase 02 P01 | 20 min | 3 tasks | 9 files |
| Phase 02 P02 | 24min | 3 tasks | 6 files |
| Phase 02 P03 | 27min | 3 tasks | 6 files |
| Phase 02 P04 | 19min | 3 tasks | 7 files |
| Phase 02 P05 | 40min | 2 tasks | 8 files |
| Phase 02 P06 | 429min | 3 tasks | 9 files |
| Phase 03 P01 | 12 min | 2 tasks | 6 files |
| Phase 03 P02 | 13min | 2 tasks | 4 files |
| Phase 03 P03 | 32 | 2 tasks | 10 files |
| Phase 03 P04 | 22 | 2 tasks | 9 files |

## Accumulated Context

### Decisions

- Phase 01 uses a private owned C17 candidate with explicit host-I/O boundaries and frozen Musashi rejection history; see PROJECT.md and preparation/DECISIONS.md.
- P01-C-14 excludes only exact 0x4AFC from the candidate subset. Original-silicon saved PC remains unknown; do not repeat the finite search or infer hardware truth.
- The candidate-level receipt remains unqualified as a frozen experiment artifact. The separate Phase 01 verifier passed bounded acceptance; CPU-01–05 are complete for that scope and Phase 02 is unblocked.
- Phase 01 effort/churn limits and all consumed attempts remain frozen in experiments/owned_cpu/budget-ledger.json. Plan 01-29 adds a 6,463-second all-agent charge; final contract totals are 86,226 active seconds and 6,540 contract-measured test/tool churn, with no pause.
- Plan 01-27 changes only derived report/receipt/accounting metadata. C2 binds the exact independent review/security report bytes; source collection remains unchanged.
- The initial project branch has no remote base; no main merge or hosted qualification is implied.
- [Phase 01]: Plan 01-29's independent CPU review and security assessment were reconciled by a fresh 10/10 whole-phase report at revision `09476ed`; see `01-VERIFICATION.md`. The report is the phase-level admission authority for the bounded subset, separate from the unchanged unqualified candidate receipt. WR-01 remains a documentation warning; original-silicon saved PC remains unknown.
- [Phase 02]: Existing `02-CONTEXT.md` contains the accepted design decisions and was refreshed after the gate passed. Plans 02-01–06 cover all 15 requirements, 18 decisions and 21 edge-probe dispositions. Six sequential waves avoid package rebuilds racing runtime edits. Plans 02-01 through 02-03 completed the executable API/runner tracer, bounded progress, exact functional controls, independent-instance comparisons, lifecycle/media contract and allocation-failure recovery. Plan 02-04 completed offline static/shared package installation, relocated C/C++ consumers, and compiled documentation. Plan 02-05 completed bounded mutation and supported sanitizer lanes. Plan 02-06 completed exact evidence, reproducible cost records, and the current-revision aggregate. Phase 02 now has 6/6 completed plans, passed whole-phase verification, and automated UAT; no human verification remains. See PROJECT-D-45 and METHODOLOGY.md for the shift-left default and rule against repeating completed UAT without relevant changes.
- [Phase 02]: Expose only a bounded instruction-boundary PC alongside run results so exact diagnostic boundaries are observable without publishing the CPU register file.
- [Phase 02]: Share one host-side diagnostic fixture module between runner and SDK tests to prevent byte-recipe drift.
- [Phase 02]: Keep allocator failpoints and full image digests behind a separately compiled test target so installed headers and the public runtime expose no test hooks.
- [Phase 02]: The fixed diagnostic profile has no caller-selected permissions field; ROM is read-only and RAM is writable.
- [Phase 02]: Allocation sweeps stop after the first failure in a candidate path, verify cleanup, and advance to the next injected position.
- [Phase 02]: Report actual guest event charges; preserve reset recovery overshoot, stopped idle progress, and invalid-request atomicity.
- [Phase 02]: Keep trace, mutation and callback-failure test state per image and absent from the production runtime.
- [Phase 02]: Claim equal-boundary determinism only for the selected schedule and distinct instances, not arbitrary partitions or same-instance concurrency.
- [Phase 02]: Use POSIX threads through the test target's Threads::Threads link because this AppleClang host lacks <threads.h>.
- [Phase 02]: Derive the alpha package version from project VERSION and require exact 0.1.0 in independent consumers.
- [Phase 02]: Keep the installed runtime package dependency-free; export only public usage requirements and install the runner plus original fixture.
- [Phase 02]: Use bounded seeded C mutation because the matching AppleClang libFuzzer archive is absent.
- [Phase 02]: Keep sanitizer flags target-private and verify the installed consumer export.
- [Phase 02]: Report process memory as unmeasured when host permissions deny process inspection.
- [Phase 02]: Bind evidence, workload, and sanitizer outcomes to exact current source and input identities, and retain failed attempts.
- [Phase 02]: Keep host time, guest cycles, owned allocation bytes, and process RSS separate; record unmeasured RSS explicitly.
- [Phase 02]: Run only the process-heavy TSan CTest lane serially after same-input serial execution confirmed parallel host contention.
- [Phase 03]: The root release-please manifest is the sole CMake project/package version source.
- [Phase 03]: The SDK carries separately relocatable static and shared package prefixes.
- [Phase 03]: Windows export inspection uses DUMPBIN output and requires the exact shared public symbol set.
- [Phase 03]: Scan exactly the source path set used by tools/release_manifest.py, with a regression test to keep both policies aligned.
- [Phase 03]: Treat a negative scan as detector coverage only; rights records remain a separate affirmative gate.
- [Phase 03]: Keep hosted CI log, secret-scanning, and publication evidence pending until captured against the configured repository.
- [Phase 03]: Local matrix evidence remains unknown for hosted support without an exact hosted runner identity.
- [Phase 03]: Hosted platform and account-level requirements stay pending until configured GitHub runs are observed.
- [Phase 03]: Draft recovery always queries existing tags and resumes only exact matching asset bytes.
- [Phase 03]: Publication is gated on trusted manifest digests for downloaded artifacts, platform consumers, and public-content rights checks.
- [Phase 03]: Hosted release authority and event behavior remain pending until exercised with configured repository credentials.

### Pending Todos

None yet.

### Blockers/Concerns

- Original-silicon saved PC, unsupported platforms, public persistence formats, board/BIOS compatibility and performance qualification remain unknown or outside scope.
- Preserve the historical odd-IRQ, fixture-UBSan, reset-accounting/NMI, BSD address-error and malformed-state/zero-request counterexamples.
- Both original Musashi adaptation attempts are consumed. Do not repeat them automatically.
- Original-silicon saved PC, unsupported platforms, public persistence formats, board/BIOS compatibility, and gameplay performance remain unknown or outside scope. WR-01 is a documentation warning carried into the Phase 02 plan; it does not block bounded CPU acceptance.
- The public SDK repairs and version PR are merged with exact-head CI/review receipts; the actual staged release remains in progress. The user explicitly approved PROJECT-D-50: independent exact-SHA GSD review replaces a second GitHub approver; the first live fork trial is deferred/unverified. Strict checks, secret isolation, first-time approval settings and all release artifact gates remain required. Continue this Task 2 through protected merge and actual staged/retry/downloaded release qualification; do not repeat the policy question, repair or accepted UAT. Effective App-token scope and post-job revocation were observed on trusted runs; installation-wide grant and actual expiry are not claimed. Private local refs must never be pushed. See [unblock evidence](phases/03-distributable-release-qualification/03-UNBLOCK-2026-10-25.md).

## Deferred Items

Items acknowledged at milestone close (none yet); future scope is outlined in ROADMAP.md.

| Category | Item | Status | Deferred At | Milestone |
|----------|------|--------|-------------|-----------|
| *(none)* | | | | |

## Session Continuity

Last session: 2026-10-25T17:09:37Z
Stopped at: Plan03-05Task2; PR11CI40214837045 pending; partial v0.2draft holds verified source asset; no owner/account wait.
Resume file: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/03-distributable-release-qualification/03-UNBLOCK-2026-10-25.md

Next action: continue approved Plan 03-05 Task 2 through protected merge and actual release qualification. Equivalent continuation command is `$gsd-execute-phase 03 --ws cpu-bus-diagnostic-sdk-alpha`. PROJECT-D-50 was explicitly approved; do not ask for that approval again or wait for a second GitHub account. Live first-time fork execution stays deferred/unverified. Preserve exact-head review/check identity and capture the staged draft, no-new-release retry, downloads and publication before completion.

Publication scope: only isolated clean-public-main branches were pushed for PRs #5–#8 and release PR #4. Root branch `fix/sdk-release-version-and-archives` still contains later local gameplay and private historical refs and was not pushed. The public candidate's full bounded history scan passes; the unrelated local all-history 512 MiB failure remains preserved. No scan limit/history was changed and no release was published. The optional GitHub installation-settings tab remains open at passkey authentication after automatic approval review rejected closing the marked handoff; it is not a prerequisite to the automated job-token scope check.

### Current delivery observation (2026-10-25)

PRs #5–#7 and final release PR #4 merged through protection with exact reviewed
heads and green checks. Versioned source `be43c51350ba40a91d65c577c6c12bf477f340c1`
has green main CI. Staging-only run `40207970322` created the exact v0.2.0 draft
but failed at draft lookup (by-tag404; list/by-ID found it). No assets or
publication. Lookup recovery and Windows packaging repairs are merged. The CLI/native-rerun seam repair is in progress within Plan03-05 Task2. No new owner approval is needed; PROJECT-D-50 is approved. Preserve the
failed result and original tag. Continue this execute step through actual
downloaded staging/retry/publication evidence before the fresh phase verifier.
