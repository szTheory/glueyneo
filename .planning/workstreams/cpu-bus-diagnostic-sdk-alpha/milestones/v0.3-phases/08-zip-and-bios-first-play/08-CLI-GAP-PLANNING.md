# Phase 08 production CLI recovery replan

Date: 2026-10-31. Mode: gaps; research reused, no new research campaign.
Scope: planning only. GUIHOLD remains active. Runtime/test source, original
Plans 01–08, completed Plan 10, old VERIFICATION and prior acceptance evidence
are unchanged by this replan. Parent orchestration owns STATE/ROADMAP,
independent plan checking and the final planning commit.

## Result and exact continuation

Revise unfinished **08-09** in place. Tasks 01 and 02 have committed work and
passing injected-host regressions, but no summary exists because ordinary
`main()` reaches recovery without production services. Add **08-09-03**, a
production CLI factory and owned lifecycle adapter in the four existing
runner/test files. Resume execution at that task; retained task gates are
regressions, not instructions to replay their completed RED cycles. This is
the smallest coherent remedy to the defect saved in 08-09-CHECKPOINT.md.

Revise **08-13** to require the six new CLI/lifecycle cases individually in the
existing recurring inventory and final source/rights checks. Plans 11 and 12
already depend on the correct producer contract, so their tasks/edges remain
unchanged. No new plan, native API, package, database, CI lane or acceptance
checkpoint is needed. Full source/decision allocation is retained in Plan 11.

Next named step after the parent completes planning/checking:
`$gsd-execute-phase 08 --gaps-only --ws cpu-bus-diagnostic-sdk-alpha`.
It implements the non-GUI factory/lifecycle repair, then the pending dependent
enforcement/registration work. It does not resume actual frontend activity.
Installed execute-phase filtering and read-only init/phase-plan-index queries
confirm this selector: resume 09-03, skip completed 10 and held non-gap 06,
then unlock 11 → 12 → 13 as their dependencies complete. No execute step ran.

## Established implementation and retained history

| Work | Evidence | Treatment |
|---|---|---|
| 08-09-01 visible observation/shared report validation | Task commits 5a694b07/a0d7de49; four exact named regressions | Preserve completed implementation |
| 08-09-02 injected two-child orchestration | Task commits 6c106df7/d17f8a01; full eight-case exact gate rerun in planning | Preserve completed implementation and user's two-child selection |
| Missing production default wiring | main → run_active_scene_frontend omits phase08_recovery_services; absent factory; helper returns incomplete without callable services | New Task 03, not an injected-only test extension |
| Existing active-scene child | run_mvs_active_scene returns after child cleanup/reaping | Do not reuse its returned result as a live process |
| 08-10 identity/player staging interruption repair | Complete summary and committed implementation | No replay or duplicate work |
| 08-06-02 actual scene/sound/notification/retry/sentinels/RSS | Partial summary, potentially interfered prior attempt and GUIHOLD | Remains incomplete/unknown; cannot be accepted from this repair |

## Decision synthesis and adversarial review

Goal: the real qualifier can perform the already selected failure/retry sequence
without a caller supplying test callbacks. The qualification run is the primary
identity; its two children have distinct invocation/start/configuration
identities. Both use the same original ZIP. Failed-child reaping must complete
before valid-child launch. Same-process retry is not required.

| Alternative | Benefit | Failure/cost | Disposition |
|---|---|---|---|
| Small owned adapter behind existing service keys; lazy default factory inside run_active_scene_frontend | Fills missing production route; existing orchestrator/validator/receipt schema reused; four existing source/test files | Must own partial starts and live capture correctly | Selected; private reversible implementation |
| Add a live-child option throughout run_mvs_active_scene | Reuses its larger scene implementation | Alters a proven reap-before-return contract and many scene/audio callers | Retain its current contract; borrow bounded owner patterns only |
| Supply callbacks only in outer test/caller | Easy injected tests already pass | Ordinary CLI remains incapable of producing evidence | Rejected; exact main-path regression required |
| General launcher framework or a new process/controller package | Could serve unrelated frontend routes | New scope/dependency with no demonstrated need | Rejected |
| Same-process menu retry | Could avoid relaunch | Reopens the user's settled two-child choice and introduces unrelated menu/system-directory changes | Rejected |

Emulation/ABI: keep native state, clocks, snapshots, SRAM/replay and public ABI
unchanged. Host integration: own only children created by this adapter, exact
effective configurations and fresh bounded logs/windows/captures. Safety:
register each process before fallible initialization; cleanup/reap even if a
callback faults before returning it. Test/oracle: actual main/factory/
orchestrator/shared validator/writer remain exercised; only OS/process/capture
and earlier scene-acquisition boundaries are faked. Delivery: preserve private
inputs/captures, current-source rights and separate publication gates.

Adversarial cases planned: timeout, partial start, early exit, capture/OCR or
collector fault, failed neutral release/reap, failed retry, missing/duplicate
records, cross-run or foreign-child IDs, process-start/config substitution,
stale images, nonprogressing video and changed/deleted/added sentinels. A
cleanup retry must not erase the first failed cleanup result. Mutable runtime
logs/config must not silently invalidate or be exempted from immutable scratch
witnesses. No process-name-wide cleanup is permitted.

Confidence: high that default wiring and owned cleanup are the missing
implementation link. Real pinned RetroArch error visibility is unobserved:
an early exit without live owned-window OCR stays unknown, not a log-derived
pass. Missing screen/OCR/focus access also remains unknown. If the later actual
route cannot expose the expected notification, retain that failure and repair
the narrow frontend route under the authorized execution/debug workflow;
synthetic coverage cannot settle presentation or gameplay.

## Dependency and ownership check

| Plan | Wave | Needs | Produces | Current disposition |
|---|---|---|---|---|
| 08-09 | 8 | Completed 08-08 | Default CLI factory/live owned lifecycle in existing four runner/test files | Resume Task 03 only |
| 08-10 | 8 | Completed 08-08 | Interruption-safe identity/player staging | Complete; skip |
| 08-11 | 9 | 08-09 and completed 08-10 | Five isolated enforcement targets and subject owners | Existing plan retained |
| 08-12 | 10 | 08-11 | Original prohibition projections and dated validation evidence | Existing plan retained |
| 08-13 | 11 | 08-12, transitively repaired 08-09 | Exact recurring IDs and final source/rights evidence | Expanded to include Task 03 |

No cycle, new shared-wave file overlap, or dependency on completion of held
08-06 exists. Plan 09's third task edits four existing files and has its own
end-to-end CLI tracer gate; there are three retained tasks total. Plan 13 still
has two tasks (three files and two files). Estimate calibration returned
factor 1, sample_count 0, confidence low. Plan 09's total retained projection
is 52000 tokens, including 22000 for the remaining repair, below half the
configured 200000-token context; no phase split is justified.

## Multi-source audit

Coverage means concrete allocation, never accepted behavior. Plan 11's full
audit remains canonical; this table checks the revision against it.

| Source | Items | Allocation | Status |
|---|---|---|---|
| GOAL | Ordinary ZIP/BIOS first play, recoverable error, accepted opening, usable release and guide | Existing 01–08; 09-03 production link; 11–13 enforcement/closure; 06-02 actual acceptance; separate shipping | COVERED, actual acceptance/publication pending |
| REQ | LOAD-01, LOAD-03, LOAD-04, PLAY-01 | Existing allocations; 09-03 and 13 registration | COVERED |
| REQ | DEL-07, DOC-04 | Existing 05/07/08, completed 10, 11–13; separate qualifying shipping | COVERED; not added to narrow 09 |
| RESEARCH | C host/core separation, existing zlib, complete bounded ZIP/refusals, full payload identity/uniqueness, equivalents, concurrency/cleanup/resource ceilings | Existing 01–04/06/08 and retained evidence | COVERED |
| RESEARCH | Whole archive/VFS/BIOS precedence, fixed notifications/lifecycle/sentinels, actual pinned scene/audio, identities/private evidence/RSS | Existing 03/04/06; 09-01/02 plus new 09-03; 11/13 | COVERED; real observation remains held |
| RESEARCH | Matching info/source/version, same-tree player package, exact consumers, rights/positive denominators/existing lanes/cost | Existing 05/07/08, completed 10, 11–13 | COVERED |
| CONTEXT | D8-01/D8-02/D8-03/D8-04/D8-05/D8-06 | Existing 01/02/06 and full Plan 11 audit; no parser/identity reduction | COVERED |
| CONTEXT | D8-07/D8-08/D8-09/D8-10 | Existing 02/03/04/06; 09 keeps exact original ZIP and explicit baseline only | COVERED |
| CONTEXT | D8-11/D8-12/D8-13 | Existing 04; retained 09-01/02 and new 09-03 default production owner | COVERED |
| CONTEXT | D8-14/D8-15/D8-16/D8-17 | Existing 05/07/08, completed 10, 11–13; separate shipping | COVERED |
| CONTEXT | D8-18/D8-19/D8-20 | Existing tests/06 actual acceptance, new 09-03, 11–13 regression/rights/privacy/review | COVERED |

No source item is dropped and no deferred Phase 09/10 capability is imported.
The corrected available-baseline prerequisite is retained without rewriting
dated research's earlier SM1 uncertainty.

## Spec-less edge/prohibition carry-forward

No SPEC exists. Read the installed specless-probe-fallback and
prohibition-probe protocols; reuse the supplied probe output and all prior
predicates without inventing fresh observations. The provided JSON has twelve
items including one unclassified row, although its aggregate says twelve
applicable/unresolved plus one unclassified. Preserve every enumerated row;
the aggregate mismatch does not imply an invented thirteenth edge.

| Supplied edge | Existing allocation / revised effect | Evidence status |
|---|---|---|
| LOAD-01 unclassified | Existing flagged A-EDGE-01; selected private player reachability owned by 06-02 | Unresolved/unclassified; no auto-backstop or pass |
| LOAD-03 empty | 03/04 null/absent BIOS fallback; 09 missing records refuse | Existing predicate retained |
| LOAD-03 encoding | 03 bounded UTF-8 host byte paths/exact flat member names | Existing predicate retained |
| LOAD-03 concurrency | 02 independent parser calls; 09-03 partial-start/fault cleanup and isolated child identity | Existing predicate retained and expanded |
| LOAD-04 adjacency | 01/02 half-open ZIP extents | Existing predicate retained |
| LOAD-04 empty | 01/02 empty/truncated archives; 09-03 absent evidence refuses | Existing predicate retained |
| LOAD-04 ordering | 02 equivalent enumeration stable/conflict rejects; 09-03 reap-before-retry ordering | Existing predicate retained and expanded |
| PLAY-01 empty | 06 missing bytes/frames/audio reject; 09-03 missing video/retry refuses | Actual acceptance still held |
| PLAY-01 encoding | 06 exact role bytes/frame/sample counts; 09 exact original ZIP identities | Existing predicate retained |
| DEL-07 boundary | 07/08 exact member/source/publication gates | Existing predicate retained |
| DEL-07 precision | 07 exact integer lengths/digest/version strings | Existing predicate retained |
| DOC-04 concurrency | Completed 10 real interruption/consumer evidence | Preserve completed work; do not duplicate |

Prohibition recall considered compatibility exaggeration, private-data exposure,
firmware substitution/acquisition, fake helper acceptance, staged-as-published
claims, secret input mutation, process-name termination, unlimited retry,
generic command/path injection and silent cleanup failures. The first five
remain the original explicit product/privacy/scope constraints assigned to
11/12; no new descriptor or claimed enforcement evidence is authored here.
Input mutation/cleanup/limits are routine behavioral/safety controls in 09-03,
not duplicate prohibition items. Generic injection/path security is canon,
handled in the threat model and later secure-phase rather than minted again.
All five original unresolved prohibitions and the unclassified edge stay
visible; implementation checks cannot certify arbitrary future operator
conduct, legal rights or unobserved frontend/publication behavior.

## Active capability contributions and checks

- Read every active planner contribution in the supplied pre-hook JSON: API
  coverage, assumption-delta, schema gate and security.
- API detector over actual plan scope returned detected=false, exit 1 (a real
  negative, not a skipped probe); no external API matrix is needed.
- Assumption-delta scan returned detected=false. Independently retain the
  user's settled run-with-child-invocations identity explicitly in Plan 09's
  assumption_delta_decision; this is not a new user checkpoint.
- No ORM/schema file patterns or database exist in this repair; no push task.
- ASVS level 1, block threshold high. Edited plans retain threat models;
  new threat IDs continue after existing maximum 35 with 36–38, all mitigate.
- Planner skill self-load returned no configured entries. No project skill
  directories were found. verify-before-complete applied to final planning
  claims; no verification/publication workflow is launched.
- Existing exact eight-case recovery gate: 8 executed, no skips, OK in 0.087s.
  This establishes only retained injected/public behavior.
- Installed frontmatter.validate with schema plan-gap-closure and
  verify.plan-structure: both edited plans valid, no errors/warnings;
  task counts 3 and 2. Files end in closing output tags; no continuation
  sentinel. Parent final validation/checker owns any subsequent edits.

## Remaining boundaries and handoff

Planning makes the code remedy executable; the production factory/lifecycle
is still unimplemented until 09-03 executes. Plan 09 remains incomplete with
no summary. All six requirements remain Pending. Actual scene/sound, visible
error, retry/sentinels and sampled RSS remain unknown under GUIHOLD; a later
explicit GUI resume is required only for that existing acceptance route.
Publication/anonymous downloads remain a separately invoked shipping step.
No firmware request, new risk acceptance or redundant hold confirmation is
needed. No next phase, frontend, input, focus, publication, or phase-level
verification is started here. The parent saves checked STATE/ROADMAP and the
final next-command handoff before offering a context reset.

## Final orchestration checks

Independent typed plan-checker returned VERIFICATION PASSED with zero blockers
or warnings; see [08-CLI-GAP-CHECK.md](08-CLI-GAP-CHECK.md). The parent reran
installed decision coverage (20/20) and plan:post gap analysis (26/26), both
passing. Requirement allocation remains 6/6. The installed planned-phase
writer ran with 13 allocated plans, and roadmap dependency annotation was an
expected no-op because existing wave headers already exist. Auto-advance
remains off. No implementation, GUI acceptance, publication or next workflow
was started.

For this run, explicit resolver routing selected planner gpt-6.1-sol/high and
checker gpt-6-luna/xhigh through the typed spawn schema. The installed init
also warned that static agent model files predate the current user config;
those files/config were not reinstalled or altered. Both actual child spawns
received their resolved model and effort. The next workflow must continue to
resolve and pass its configured model/effort rather than silently rely on
stale baked defaults.

Planning files are saved in the workstream; the original unrelated config,
preparation edits, deleted root HANDOFF and older untracked notes are outside
this planning commit. No branch switch or public push occurred. The final
read-only handoff receipt is ignored at
`build/phase08-cli-gap-planning/handoff.json`; it checks referenced reports,
private manifest/input availability and retained logs without exposing private
paths. Context can be cleared in this checkout after these checks; a fresh
clone or removal of ignored local/build evidence cannot recreate private inputs.
