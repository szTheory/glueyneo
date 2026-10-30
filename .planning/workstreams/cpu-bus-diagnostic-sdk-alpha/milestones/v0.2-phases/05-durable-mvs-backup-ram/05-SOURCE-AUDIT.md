# Phase 05 — Planning source and decision audit

Planning only, 2026-10-26. No Phase 05 runtime test was executed and SAVE-01–04 remain pending. Four plans, ten tasks, four dependency waves. Calibration returned factor 1, sample_count 0, confidence low; estimates are 36000/28000/29000/21000 raw and calibrated tokens respectively. Exact implementation costs remain unmeasured.

## Dependency and file ownership

| Plan | Wave | Needs | Creates / expands | Checkpoint |
|---|---:|---|---|---|
| 05-01 | 1 | Accepted Phase 04 native code and current CTest/Unity | Working guest-store/save-only process tracer, safe core and host guards, immutable original guest, initial contract | None |
| 05-02 | 2 | 05-01 save API and guest | Native boundary/receipt tests, checked lifecycle and atomic failure witnesses | None |
| 05-03 | 3 | 05-02 checked transitions | Extracted host module, fault/reconciliation and stage-interruption/ordering proof | None |
| 05-04 | 4 | 05-03 full case set and measured outcomes | Focused recurring verifier, existing export/CI consistency, final rights/docs/review | None |

All waves are sequential because instance/header/CMake or reference-process files overlap. This is actual shared-file and host/native transition coupling, not artificial SUMMARY chaining. Ten tasks are grouped 3/2/2/3; each task modifies at most five named files. The tracer is the only leading tracer task; later tasks deepen the proven slice. Each task names executable verification and observable failure direction. Test targets/flags are deliberate new artifacts, not claims they already exist. Test scaffolds are created within their production slice before its command is run; no disconnected foundation wave.

Owned decisions are reversible/costly inside this unpublished implementation. The user delegated exact API/envelope/module fields in CONTEXT.md. Canonical save-byte policy and explicit intentional rollback/discard are settled D5 decisions. No new one-way external publication is performed; Phase 07 owns publication, so no ceremonial decision/UAT checkpoint is inserted.

## Revision 1 — checker finding dispositions

Planning revision only; no SAVE requirement or D5 decision is weakened, no runtime campaign is claimed, and four plans/ten tasks/four serial waves remain. The checker reported zero blockers and four warnings. Scope warnings remain explicitly accepted advisory exceptions; they are not relabeled as count-compliant or silently removed from files_modified. Documentation warnings are addressed by direct assertions and negative controls, pending actual implementation/execution.

| Finding | Required property / evidence | Disposition | Concrete change / rationale |
|---|---|---|---|
| 05-01 scope_sanity | Per-plan file-scope target; 12 declared paths above advisory 10 | ACCEPTED WARNING | Retain 12 honest paths: task 1 runtime/build/process (5), task 2 fixture/provenance (5), task 3 four contracts plus existing supervisor (5). Serial ownership and 36,000-token low-confidence estimate below 100,000-token budget bound one coherent tracer. No hidden files or extra subsystem; any task beyond five files must be re-sliced. |
| 05-01 task_completeness, task 3 | Verification must fail when API/envelope/ownership/lifecycle/host claims are absent or inconsistent | ADDRESSED IN PLAN | Existing test_save_process.py gains --mode docs/check_save_docs, direct semantic table checks against actual symbols/export bytes/query transitions/host trace, explicit file/row diagnostics and four in-memory omission/contradiction controls. Task now owns five files and has a direct automated command plus immediate fails_when; artifacts/CLI/assertions and validation row registered. |
| 05-04 scope_sanity | Per-plan file-scope target; 14 declared paths above advisory 10 | ACCEPTED WARNING | Retain 14 honest paths: task 1 verifier/build/exports plus regression (5), task 2 current contracts (4), task 3 provenance/testing/CI parity (5). Serial wave 4 ownership and 21,000-token low-confidence estimate below 100,000-token budget bound current integration work. Reuse existing docs helper; no additional module or undeclared runtime file. |
| 05-04 task_completeness, task 2 | Verification must fail when measured host/support/loss claims are absent or inconsistent | ADDRESSED IN PLAN | suite_save calls the same docs helper with require_measured=True and actual generated stage/support/source/build/input/resource observations. Five measured-document mutation cases must fail save.docs-measurements; all four docs receive direct assertions. Task 2's final suite gate rejects missing/contradictory rows, stale identity, unsupported host claims, exceeded ceilings and missing loss limits. Task 1 uses registration/export checks; final whole-suite acceptance follows task 2's docs edits. |

Authority stays implementation/output first: compact current contract rows are compared semantically, not by whole-prose snapshots or document hashes. Missing/contradictory rows fail with explicit diagnostics. Measurement history is identity-bound; rerun timing checks resource ceilings rather than requiring exact elapsed equality. A non-Darwin native pass preserves the separately identified tested-host matrix and remains unqualified for SAVE-04. No new evidence framework or ceremonial human approval is introduced (D5-19).

## Multi-source coverage

| SOURCE | ID | Feature / requirement | Plan / task | Status |
|---|---|---|---|---|
| GOAL | Phase 05 | Fresh processes retain modeled MVS SRAM with explicit ownership and one disk history | 05-01..04 | COVERED |
| GOAL | SC-1 | Original guest writes distinct values, fresh reader consumes them; save-only proof | 05-01-01/02, 05-03-02 | COVERED |
| GOAL | SC-2 | Stale/foreign/load/branch/reordered work cannot clean newer pending data | 05-01-01, 05-02-01/02 | COVERED |
| GOAL | SC-3 | Reset retention, failed replacement/import continuity, explicit save/discard | 05-02-02, 05-03-01/02 | COVERED |
| GOAL | SC-4 | Ordered publication, fault/interruption recovery, stage/platform/loss boundaries | 05-03-01/02, 05-04-02 | COVERED |
| REQ | SAVE-01 | Fresh guest consumption of prior guest stores | 05-01, 05-02, 05-03, 05-04 | COVERED |
| REQ | SAVE-02 | Nonrewinding ACK provenance and newer pending data | 05-01, 05-02, 05-03, 05-04 | COVERED |
| REQ | SAVE-03 | Reset/import/replacement/unload/destruction ownership | 05-01, 05-02, 05-03, 05-04 | COVERED |
| REQ | SAVE-04 | Reference host ordered commits and truthful failure outcomes | 05-01, 05-03, 05-04 | COVERED |
| RESEARCH | R-1 | Three responsibility domains: SRAM, instance lineage, host disk | 05-01-01/03, 05-03-01 | COVERED |
| RESEARCH | R-2 | Owned canonical 96-byte header, bounded 65536-byte payload, existing hash | 05-01-01, 05-02-01 | COVERED |
| RESEARCH | R-3 | Distinct semantic save ID and conservative slot/media association | 05-01-01/03, 05-04-02 | COVERED |
| RESEARCH | R-4 | Sized query/export/import/ACK, no retained pointer or core I/O | 05-01-01, 05-02-01 | COVERED |
| RESEARCH | R-5 | Host scope and four nonwrapping counters outside snapshots | 05-01-01, 05-02-01/02 | COVERED |
| RESEARCH | R-6 | Checked candidate lifecycle, in-place SRAM atomic restore/import | 05-02-02 | COVERED |
| RESEARCH | R-7 | Darwin exclusive temp/write/F_FULLFSYNC/close/rename/directory sync/ACK | 05-01-01, 05-03-01 | COVERED |
| RESEARCH | R-8 | Uncertain post-rename outcomes and bounded reconciliation | 05-03-01/02 | COVERED |
| RESEARCH | R-9 | Target-only recovery, first-create versus replacement, no orphan promotion | 05-03-01/02 | COVERED |
| RESEARCH | R-10 | Original two-value guest and causal assertion controls | 05-01-01/02, 05-03-02 | COVERED |
| RESEARCH | R-11 | Malformed/alias/OOM/receipt/exhaustion/isolation seam matrix | 05-02-01/02 | COVERED |
| RESEARCH | R-12 | Host fault/stage kill/obsolete writer tests separate from ACK | 05-03-01/02 | COVERED |
| RESEARCH | R-13 | Exact CTest routes, existing verification/CI, bounded cost | 05-04-01/03 | COVERED |
| RESEARCH | R-14 | Security, rights/source identity and narrow support limits | Every threat model, 05-01-02, 05-04-02/03 | COVERED |
| CONTEXT | D5-01 | SRAM-only canonical medium, metadata integrity, all byte values valid | 05-01-01/03, 05-02-01 | COVERED |
| CONTEXT | D5-02 | Separate identities, host slot policy, one metadata codec | 05-01-01/03, 05-03-01, 05-04-02 | COVERED |
| CONTEXT | D5-03 | Compact sized buffer API, atomic imports, faulted recovery export | 05-01-01, 05-02-01/02 | COVERED |
| CONTEXT | D5-04 | Nonreused host scope plus load/branch/mutation/export provenance | 05-01-01, 05-02-01 | COVERED |
| CONTEXT | D5-05 | Latest successful unconsumed receipt only, failed export preserves | 05-01-01, 05-02-01, 05-03-01 | COVERED |
| CONTEXT | D5-06 | Effective byte/word changes, A-B-A, no wrap or guest write failure | 05-01-01, 05-02-01 | COVERED |
| CONTEXT | D5-07 | Successful/equal-byte restore new pending branch, rejected restore atomic | 05-01-01, 05-02-02, 05-03-02 | COVERED |
| CONTEXT | D5-08 | Startup attested baseline, no clean/reset loophole, absent/error distinction | 05-01-01, 05-02-02, 05-03-01 | COVERED |
| CONTEXT | D5-09 | Reset/watchdog retain; dirty/baseline/host work separate | 05-01-01, 05-02-02, 05-03-01 | COVERED |
| CONTEXT | D5-10 | Legacy signatures, explicit checked save/discard, fallible candidate first | 05-02-02, 05-03-01/02, 05-04-02 | COVERED |
| CONTEXT | D5-11 | One synchronous writer/immutable transfer, actual publication barriers | 05-01-01, 05-03-01/02 | COVERED |
| CONTEXT | D5-12 | Exclusive temp, full write/sync/close/replace/namespace sync, ACK last | 05-01-01, 05-03-01 | COVERED |
| CONTEXT | D5-13 | Three outcomes, after-rename uncertainty, no readback ACK, dead tokens | 05-03-01/02 | COVERED |
| CONTEXT | D5-14 | Authoritative target only, first-create/replacement, bounded invalid recovery | 05-03-01/02 | COVERED |
| CONTEXT | D5-15 | Actual Darwin/local filesystem/stages/loss windows, no universal durability | 05-03-01/02, 05-04-02 | COVERED |
| CONTEXT | D5-16 | Same original guest, two values, read-before-write causal fresh proof | 05-01-01/02, 05-03-02 | COVERED |
| CONTEXT | D5-17 | Full native transition/atomicity/hostile/OOM/exhaustion matrix | 05-02-01/02 | COVERED |
| CONTEXT | D5-18 | Independent disk/ACK, faults/kills/barriers, named negative controls | 05-02-01, 05-03-01/02 | COVERED |
| CONTEXT | D5-19 | Existing CTest/Unity/CI, bounded per-invocation cost, zero human UAT | All task commands, 05-04-01/03 | COVERED |

No missing source item. Context deferred ideas, Phase 06 raw frontend policies and Phase 07 installed examples/distribution/AUD repairs are exclusions, not gaps. Updating an existing strict shared-export assertion for the new native ABI does not publish a package or repair AUD-03. No new dependency/install, private-game save feature, platform campaign or hardware-fidelity claim is introduced.

## Spec-less edge accounting

Input: six engine rows, all unresolved; no phase SPEC/edge section. Four classifiable rows receive explicit locked-decision criteria as ordinary `must_haves.truths`; two unclassified rows remain flagged assumptions. No backstop or human UAT is invented.

| Row | Requirement / category | Authoring disposition | Location |
|---:|---|---|---|
| 1 | SAVE-01 / unclassified | UNRESOLVED flagged classification assumption; no automatic resolution | 05-01 Design and reversibility |
| 2 | SAVE-02 / unclassified | UNRESOLVED flagged classification assumption; no automatic resolution | 05-01 Design and reversibility |
| 3 | SAVE-03 / idempotency | Resolved explicit: repeated startup import fresh lineage; repeated discard no durability; duplicate ACK rejected | 05-02 must_haves + 05-02-02 |
| 4 | SAVE-03 / concurrency | Resolved explicit: one caller, own lineage, host work resolved before destructive transitions | 05-02 must_haves + 05-03-02 |
| 5 | SAVE-04 / idempotency | Resolved explicit: unresolved retry completes entire retained transaction protocol before ACK | 05-03 must_haves + 05-03-01 |
| 6 | SAVE-04 / concurrency | Resolved explicit: actual publication barriers and obsolete disk negative control | 05-03 must_haves + 05-03-02 |

Accounting: 6 surfaced = 4 explicit truths + 2 flagged assumptions. Unclassified means incomplete probe classification, not an unresolved product preference; D5-16/D5-17 remain mandatory concrete tests.

## Prohibition recall and precision

Adversarial raw candidates were considered per requirement before filtering:

| Requirement | Raw candidates (~10 each) | Precision disposition |
|---|---|---|
| SAVE-01 | host-byte-only proof; write-before-read masking; changed guest bytes across values; no-import false positive; snapshot handoff; unbounded media; stale fixture hash; corrupted file defaults; publish private media/saves; imply hardware truth | First eight are routine test/codec correctness owned by edge/tasks; retain bespoke rights boundary; hardware-truth overclaim is already an explicit scope constraint reinforced by final docs |
| SAVE-02 | address-only scope; scope reuse; counter wrap; A-B-A reuse; re-export replay; failed-export supersession; duplicate ACK; foreign ACK; stale cleaning; imply ACK authenticates host truth | First nine are routine protocol correctness already planned; last is documented native trust boundary, not a new ethics prohibition |
| SAVE-03 | reset clears bytes; watchdog cleans; clean permits runtime import; rejected restore dirties; equal restore revives tokens; OOM discards owner; destroy changes ABI; hidden flush; unresolved discard; disguise intentional rollback as preserving newer disk history | First nine are routine lifecycle correctness already planned; retain bespoke transparent rollback/loss boundary |
| SAVE-04 | short writes ignored; close retry confusion; target truncation; weak sync fallback; orphan promotion; time-based kills; missing first-create; stale disk last; path traversal; universal power-loss claim | First eight are routine host correctness; path traversal is canonical security owned by threat model/gsd-secure-phase (breadcrumb, not minted); combine power-loss overclaim with retained transparency boundary |

Two retained items were passed through the installed `projectProhibitions` serializer from `bin/lib/probe-core.cjs`. Its exact descriptorless projection is copied into 05-01 `must_haves.prohibitions`, with status unresolved and explicit flagged-unverified reasons. No `check_*` descriptor exists or is fabricated. Accounting: 2 retained = 2 authored prohibitions; both remain flagged-unverified, distinct from runnable machine checks and not converted to required human UAT.

## Capability and discovery dispositions

- Processed all active planner contributions in array order: API coverage, assumption delta, schema gate, security.
- API coverage detector inspected actual Phase 05 ROADMAP section plus all four plans and returned detected:true from native SDK prose. Scope contains no external API integration: this is the owned native C ABI and host OS file calls. Reasoned `COVERAGE.md` declaration records the false positive; no invented service matrix.
- Assumption-delta scan already returned detected:false in orchestration; no identity question or checkpoint is pending.
- No ORM/schema file patterns occur in scope; database push does not apply.
- Security ASVS L1/block high: T-05-01..16 are unique across plans; reserved T-05-SC appears in each. No package-manager install task exists; no legitimacy checkpoint needed.
- Research-first discovery is complete via 05-RESEARCH.md and 05-PATTERNS.md; planning verifies current source seams and runner options, without launching runtime campaigns. Graphify is disabled, so no graph claim is used; no project-local skill entries were found and configured planner skills query was empty.
- Existing-source paths were checked with git ls-files, including header/instance/private header/CMake/current SDK fixtures/consumer export checker/verifier/workflow/docs. New source paths are expressly listed in each plan's artifact section. Source-only plan validation runs are not runtime acceptance.

## Execution evidence contract

Every final SUMMARY must emit supported YAML `coverage` block mappings with unique id, description, requirement, human_judgment false, nonempty verification list of supported kind (`unit`, `integration`, `e2e`) and exact executed command ref/status. Classify coverage with the installed tool before phase verification. Current evidence must identify source/config/input, named assertions and denominator, failure history and tested platform. No symbolic green result, descriptorless prohibition flag or unsupported host record substitutes for a direct current machine claim. Independent implementation/repair review remains inside the authorized execute run, with named workflow pause before phase verification.
