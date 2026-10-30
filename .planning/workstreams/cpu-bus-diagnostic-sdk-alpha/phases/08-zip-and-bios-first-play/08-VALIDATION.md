---
phase: "08"
slug: "zip-and-bios-first-play"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-10-30"
---

# Phase 08 — Validation Strategy

Planning contract only. No Phase 08 implementation, test run, frontend run or
new qualification is established here. Research and the final plans own exact
commands; the planner must fill this map with final task/wave/threat references.

## Test Infrastructure

Existing target-based CMake, pinned Unity, CTest presets, Python unittest
consumers and the opt-in local actual-RetroArch runner are the test owners.
No framework installation is needed. Use `CMakePresets.json` and
`08-RESEARCH.md#validation-architecture` for current owners and prerequisite
builds. Future new commands must be implemented before a task depends on them.

- Quick checks: focused built CTests using `--output-on-failure --no-tests=error`.
- Phase checks: affected importer/frontend, sanitizer, native state/save,
  packaging/rights and documentation owners, with actual ZIP-route scene evidence.
- Existing commands include `python3 tools/verify_sdk.py --suite frontend`,
  `python3 tools/verify_sdk.py --suite release-consumer` and
  `python3 tools/verify_playable.py --check-docs`.
- Runtime/feedback latency is unmeasured; record observed cost during execution.
  Keep checks bounded by time, bytes, candidate attempts and per-invocation
  emulated execution. Do not invent finite lifetime observation slots.

## Sampling Rate

Run each task's focused checks after its behavioral changes. Run affected
integration checks after each dependent wave; serialize shared output mutations.
Run consolidated affected phase checks before verify-work. Do not rerun
unchanged unrelated campaigns. No watch mode; no three consecutive tasks may
lack automated verification or an explicit Wave 0 producer dependency.

## Requirement Verification Map

| Requirement | Secure/accepted behavior | Owner | Availability |
|---|---|---|---|
| LOAD-01 | Whole ZIP, unique payload-verified MSX normalization; preserved GNFX/GNMV routes | Importer mutations and frontend callback tests; private actual ZIP runner | Existing owners; ZIP coverage must be added |
| LOAD-03 | System-first fixed BIOS lookup; invalid-present stops; role validation | Synthetic parser and VFS/path callback tests | Wave 0 additions to existing owners |
| LOAD-04 | Bounded rejection; native atomicity; failed-then-valid frontend with save/input sentinels | Mutation, lifecycle, state/receipt retention and notification checks | Existing owners; route coverage must be added |
| PLAY-01 | Existing finite opening movement/actions/release/composition/scroll/music/firing through new ZIP/BIOS route | Existing private scene/sound controls and pinned RetroArch | New route binding; matching private SM1 availability unresolved |
| DEL-07 | Matched core/info/version and source-bound staged player members; protected separately invoked shipping | Existing package/release consumers, manifests and rights scanners | Player member checks must be added; publication is a later named step |
| DOC-04 | Short player README and owning first-play guide agree with runtime/artifacts | Existing documentation checks extended for player route | Wave 0 player doc assertions |

## Wave 0 Requirements

- Add original synthetic public ZIP/firmware-shaped fixtures through test-only
  metadata; no synthetic production profile admission.
- Extend existing owners for alias identity, ambiguity, ignored extras, bounds,
  complete stream consumption, failures/cleanup and separate-call isolation.
- Extend callbacks for fullpath/memory negotiation, VFS/fallback, BIOS lookup,
  failure notification, sentinels and valid-after-failure recovery.
- Add exact player archive/member/info/version/doc checks to existing consumers.
- Bind the existing private scene runner to ZIP/BIOS normalization and accepted
  causal video/audio checkpoints. No planning-time gameplay.
- Record allocation-stage accounting and measured high-water during execution;
  include old/native media, extras, scratch, zlib and frontend buffers.

## Manual-Only Verifications and External Prerequisites

Target zero required human checks for machine-observable behavior. A missing
matching private BIOS is an external prerequisite, not a human UAT checkbox.
The supplied board archive lacks SM1; public fixtures and prior GNMV receipts
cannot close the new private ZIP-play claim. Keep it blocked if matching inputs
are unavailable and continue independent public implementation/checks.

Publication remains a separately invoked shipping step; staging cannot satisfy
the obtain-a-release part of DEL-07. Phase 10's complete delivered-byte route
must neither be claimed here nor delay the useful early release.

## Validation Sign-Off

- [ ] Final per-task map matches executable plan tasks and threat references.
- [ ] All tasks have automated verification or explicit producer dependencies.
- [ ] Every missing check is produced before first consumer; no watch flags.
- [ ] Focused and affected integration evidence is current and failures retained.
- [ ] Private/public evidence and shipping/execute boundaries remain distinct.
- [ ] Nyquist audit has run; only then update compliance/status from evidence.

Approval: pending execution and installed validation workflow.

## Final executable task map

Planning produced eight plans and eighteen tasks. Every plan leads with a real
consumer tracer; new checks/flags/classes are created by the task that first
uses them. No builds, tests, frontend or game ran in planning. Status remains
draft, `nyquist_compliant: false`, `wave_0_complete: false`.

All commands assume repository root. Configure with the existing named preset
and build before CTest; each PLAN records the full exact automated command and
observable failure condition. Every CTest selector uses `--no-tests=error`.
Python owners must show positive case/assertion counts; a zero-discovery result
is failed evidence even where unittest itself exits zero. New test producers
must make nonzero coverage machine checked. No text-count/negative-grep gates
are used. Preset builds, package staging and frontend/device use are serialized
across parallel plans; only disjoint source edits may overlap.

| Task | Wave | Requirements | Automated owner / specific check | Producer/dependency | Threat refs | Current status |
|---|---|---|---|---|---|---|
| 08-01-01 | 1 | LOAD-01, LOAD-04 | owned-debug: mvs_import_contract, mvs_media_contract, mvs_synthetic_trace | This task extends executable→native fixture check and produces host API | T-08-02 | Not run |
| 08-01-02 | 1 | LOAD-01, LOAD-04 | owned-debug: mvs_import_mutation, mvs_failure_diagnostics, mvs_import_contract | 08-01-01; this task adds exact structural controls | T-08-01 | Not run |
| 08-01-03 | 1 | DEL-07 and truthful phase requirement bookkeeping | unittest test_phase08_completion.py | This task produces project-local summary/requirement reconcile and read-only check before the first execute summary | T-08-23 | Not run |
| 08-02-01 | 2 | LOAD-01, LOAD-03, LOAD-04 | owned-debug: mvs_import_contract, mvs_media_contract, mvs_failure_diagnostics | 08-01; this task adds aliases/native continuation | T-08-03 | Not run |
| 08-02-02 | 2 | LOAD-04 | sdk-asan-ubsan: mvs_import_contract, mvs_failure_diagnostics, mvs_import_fuzz_corpus | 08-02-01; this task adds allocation/work/concurrency observations | T-08-04, T-08-05 | Not run |
| 08-03-01 | 3 | LOAD-01, LOAD-03 | owned-debug: libretro_callback, mvs_callback_contract, libretro_frontend_registration | 08-02; this task produces ZIP/BIOS callback frame route | T-08-08 | Not run |
| 08-03-02 | 3 | LOAD-01, LOAD-03, LOAD-04 | Same existing callback tests with full VFS/path/override/precedence matrix | 08-03-01; this task adds variant assertions | T-08-06, T-08-07, T-08-08 | Not run |
| 08-04-01 | 4 | LOAD-04 | owned-debug: libretro_callback, libretro_mvs_state_rejection, libretro_mvs_retention | 08-03; this task produces notification/retry/fault checks | T-08-09, T-08-11 | Not run |
| 08-04-02 | 4 | LOAD-04 | sdk-asan-ubsan: mvs_media_contract, libretro_mvs_state_rejection, libretro_mvs_retention, libretro_callback | 08-04-01; this task adds pointer/receipt/future-behavior and sentinel checks | T-08-10 | Not run |
| 08-05-01 | 5 | DEL-07 | owned-debug: libretro_callback, libretro_frontend_registration | 08-04; this task produces identity/header/info checks | T-08-12 | Not run |
| 08-05-02 | 5 | DOC-04 | python3 tools/verify_playable.py --check-docs | This task adds player-guide/source/package-path assertions before use | T-08-13 | Not run |
| 08-06-01 | 6 | PLAY-01, LOAD-01 | unittest test_retroarch_smoke.py and test_mvs_qualification.py; real mvs_callback_contract CTest | 08-05 completes shared owned-debug build first; this task produces content-route/manifest flags and synthetic route/evidence tests | T-08-14 | Not run |
| 08-06-02 | 6 | PLAY-01, LOAD-03, LOAD-04 | unittest test_frontend_replay.py; qualify_local_boot.py actual ZIP frontend scene command in 08-06 | 08-06-01; matching explicit private bytes and pinned frontend required for private claim | T-08-14, T-08-15, T-08-16 | Not run; matching SM1 unresolved |
| 08-07-01 | 6 | DEL-07 | test_release_consumer.py PlayerArchiveTests -v; test_check_package.py | 08-05; this task creates focused class and real installed player consumer | T-08-17 | Not run |
| 08-07-02 | 6 | DEL-07, DOC-04 | test_delivery_contract.py --mode unit (includes new PlayerDeliveryTests); unittest test_release_identity.py | 08-07-01; this task creates focused class, Phase 08 live receipt support and player asset protections | T-08-18, T-08-19 | Not run; publication separate |
| 08-08-01 | 7 | LOAD-01, LOAD-03, LOAD-04, DEL-07 | verify_sdk.py --suite frontend; test_public_content.py | 08-07 and available prior public source; this task updates current provenance/inventories | T-08-20 | Not run |
| 08-08-02 | 7 | LOAD-04, DEL-07 | verify_sdk.py --suite ci-policy; focused sdk-asan-ubsan importer/fuzz/callback/retention CTests | This task extends existing classification/denominator controls | T-08-21 | Not run |
| 08-08-03 | 7 | All phase requirements | verify_sdk.py --suite release-consumer; verify_playable.py --check-docs; test_public_content.py | Final public edits and 08-07 staged player consumers; refresh final rights first | T-08-20, T-08-22 | Not run; private acceptance/publication retain separate status |

Reserved T-08-SC appears in every plan: reuse existing immutable zlib and
dependency/notices closure; no package-manager install is planned. Security is
ASVS L1 with unresolved high/critical findings blocking. Threat identifiers
T-08-01 through T-08-23 are unique phase-wide. No auth/session application,
database schema push, AI system or new GUI infrastructure is applicable.

## Source coverage audit

All implementation obligations are planned. COVERED means a task exists, not
that its code, tests, private acceptance or publication have passed.

| Source | ID / subject | Plan/tasks | Status / limits |
|---|---|---|---|
| GOAL | Ordinary ZIP/BIOS MSX opening, installation, useful docs/recoverable errors | 08-01–08-08 | COVERED; actual private route and release publication still pending |
| REQ | LOAD-01 | 08-01, 02, 03, 06 | COVERED |
| REQ | LOAD-03 | 08-02, 03, 04, 06 | COVERED |
| REQ | LOAD-04 | 08-01–04, 06, 08 | COVERED |
| REQ | PLAY-01 | 08-06; 08-08 status/integration | COVERED; absent matching private input blocks this claim only |
| REQ | DEL-07 | 08-01-03, 05, 07, 08 | COVERED preparation, executable completion guard and separate qualifying shipping continuation; publication pending |
| REQ | DOC-04 | 08-05, 07, 08 | COVERED |
| CONTEXT | D8-01 shared host C/zlib seam | 08-01-01 | COVERED |
| CONTEXT | D8-02 complete ZIP subset/refusals | 08-01-02 | COVERED; research preflight found no descriptors |
| CONTEXT | D8-03 stage resource/work/isolation | 08-02-02, 03-01, 06-02 | COVERED |
| CONTEXT | D8-04 full-identity aliases | 08-02-01 | COVERED |
| CONTEXT | D8-05 unique role images/extras | 08-02-01 | COVERED |
| CONTEXT | D8-06 normalized identity/continuation | 08-02-01 | COVERED |
| CONTEXT | D8-07 whole archive/overrides/VFS | 08-03-01/02 | COVERED |
| CONTEXT | D8-08 deterministic BIOS precedence | 08-03-01/02 | COVERED |
| CONTEXT | D8-09 admitted firmware roles | 08-02-01, 03-02 | COVERED |
| CONTEXT | D8-10 private prerequisite/no substitute | 08-06-02 | COVERED; unresolved input retained |
| CONTEXT | D8-11 errors/notification/privacy | 08-01-01, 04-01, 06-02 | COVERED |
| CONTEXT | D8-12 native retention/frontend recovery | 08-04-01/02 | COVERED |
| CONTEXT | D8-13 save policies/sentinels | 08-04-02, 05-02 | COVERED |
| CONTEXT | D8-14 player archive/same install | 08-07-01 | COVERED |
| CONTEXT | D8-15 matching info/version | 08-05-01, 07-01 | COVERED |
| CONTEXT | D8-16 short README/guide/owners | 08-05-02 | COVERED |
| CONTEXT | D8-17 early separate qualifying release | 08-07-02, 08-08-03 | COVERED handoff; actual publication stays pending |
| CONTEXT | D8-18 recurring synthetic/control checks | 08-01–04, 06–08 | COVERED |
| CONTEXT | D8-19 exact actual frontend scene | 08-06-01/02 | COVERED |
| CONTEXT | D8-20 privacy/rights/CI/cost | 08-06, 08-08 | COVERED |
| RESEARCH | Pure host parser, pinned zlib, no native I/O | 08-01, 03 | COVERED |
| RESEARCH | Full local/central records, unsupported features, no selected descriptors | 08-01-02 | COVERED |
| RESEARCH | Verified identity/aliases/unique output and safe extras | 08-02-01 | COVERED |
| RESEARCH | All-stage compressed/expanded/native/frontend/zlib accounting | 08-02-02, 03-01, 06-02 | COVERED; actual high-water not yet measured |
| RESEARCH | Reentrancy/CRC initialization/cleanup | 08-02-02 | COVERED |
| RESEARCH | Callback variants/firmware/notifications | 08-03/04/06 | COVERED |
| RESEARCH | Info/package source ownership assumption A1 | 08-05/07 | COVERED: new canonical info source, existing install/release owners selected |
| RESEARCH | Native/state/save retained contracts | 08-02/04/08 | COVERED |
| RESEARCH | SDK/source consumers/rights/protected pipeline | 08-07/08 | COVERED |
| RESEARCH | Missing raw sound-ready input and payload integrity | 08-06-02 | COVERED explicit acceptance blocker; no media acquisition |
| RESEARCH | Focused CTest/fuzz/sanitizer, exact frontend controls and security | All plans | COVERED |

Deferred/excluded by approved ownership: Last Blade 2 and final both-games
layout acceptance (Phase 09); full delivered-byte player proof and provider
handoff (Phase 10); actual Playstead implementation in its consumer project;
universal archives/collections, alternate BIOS/AES/P2 and broad compatibility.
The Phase 08 selected MSX ZIP/layout and useful early release are not deferred.

## Spec-less edge projection

No SPEC exists; fallback is default enabled with both sections absent. The
deterministic report proposed 12 items, including one unclassified. Eleven
defensible acceptance criteria were lifted into plan `must_haves.truths`;
unclassified LOAD-01 remains unresolved and flagged as an assumption, never
auto-dismissed/resolved. This report preserves the probe even if temporary
orchestrator files disappear.

| Requirement/category | Explicit predicate / assumption | Plan | Resolution |
|---|---|---|---|
| LOAD-01 unclassified | A-EDGE-01: classifier did not identify an edge family; retain goal/user/native-route reachability review, rather than invent a predicate | 08-01/03; final independent plan/phase review | Unresolved, flagged assumption |
| LOAD-03 empty | Null/empty/unavailable system dir or absent file falls back; no usable candidate yields missing remedy | 08-03 truths/task 02 | Explicit |
| LOAD-03 encoding | UTF-8 frontend path byte limits; exact flat archive-name bytes, no Unicode/case normalization | 08-03 truths/task 02 | Explicit |
| LOAD-03 concurrency | Independent parser calls isolate state; failure/interruption cleans up without peer mutation | 08-02 truths/task 02 | Explicit |
| LOAD-04 adjacency | Half-open spans touching are valid; shared bytes and duplicate raw names reject | 08-01 truths/task 02 | Explicit |
| LOAD-04 empty | Empty/truncated archive rejects deterministically before admission | 08-01 truths/task 02 | Explicit |
| LOAD-04 ordering | Equivalent permutations yield identical normalized roles; conflicts reject regardless of order | 08-02 truths/task 01 | Explicit |
| PLAY-01 empty | Missing/empty required inputs cannot pass; private prerequisite stays blocked | 08-06 truths/task 02 | Explicit |
| PLAY-01 encoding | Compare exact native role/frame/sample bytes and counts, no text normalization | 08-06 truths/tasks | Explicit |
| DEL-07 boundary | Missing/extra/duplicate/wrong-platform/stale/digest-invalid asset refuses before publish | 08-07 truths/tasks | Explicit |
| DEL-07 precision | Exact strings for semver/digests, integer member lengths without rounding | 08-05 truths; 08-07-02 tests | Explicit |
| DOC-04 concurrency | Interrupted generation/staging never presents partial identity/info as complete; one source owner | 08-05 truths; 08-07 staging | Explicit |

## Prohibition recall and projection

Adversarial recall considered each of the six requirements. Precision dropped
routine cleanup/input-mutation/error-engineering items into their ordinary
tests and routed generic traversal/injection to the STRIDE/security owners.
Kept five bespoke intent constraints: no universal-compatibility implication,
no acquired/synthesized/substituted firmware, no helper/old-receipt gameplay
substitution, no staged-as-published claim and no private-media publication.

Each kept item was projected using installed
`probe-core.cjs::projectProhibitions` into the relevant plan frontmatter,
preserving `status: unresolved`, statement and reason. No wired Node/ESLint
descriptor exists for this C/Python project, so none is fabricated. They remain
descriptor-less **flagged-unverified**; ordinary C/Python regressions are useful
evidence but cannot be mislabeled as the installed prohibition enforcement's
fail-first proof. No item was auto-dismissed. Final verify/review must retain
that flag and route the actual evidence under installed policy.

## Planning integration notes and handoff

- Installed assumption-delta scan returned `detected: false`; no checkpoint
  is triggered. Native normalized media remains primary; ZIP storage identity
  is packaging detail, and existing compatibility IDs remain separate.
- Schema detection: N/A, no ORM paths or schema/data-store changes exist.
  No UI/AI-system design contract is applicable to this local C host adapter.
- API-coverage detector ran on the final phase section plus all eight plans:
  `detected: false`, no signals (exit 1 is its documented negative verdict).
  No checkpoint or coverage matrix applies. Existing pinned libretro/zlib
  contracts are used within their explicitly bounded scope.
- Graph context is disabled by project configuration; calibration returned
  factor 1, zero samples, confidence low, used verbatim in every estimate.
- Existing source paths were grounded through `git ls-files`; new paths and
  symbols/flags/fields are enumerated per plan. Installed-runtime mirrors are
  references only, never project source edit targets.
- Plan 06 now depends on 08-05 and runs in wave 6, alongside independent
  package Plan 07. This orders the mutable owned-debug core/identity producer
  before the scene consumer without delaying packages on missing private SM1.
  Plan 06 may retain blocked private acceptance. Plan 08 intentionally depends
  only on public package Plan 07 and preserves Plan 06 status; missing SM1 is
  not a public-code or rights/CI prerequisite. Finish all public source edits
  before final inventories. No plan dependency permits a later private pass
  to retroactively manufacture earlier evidence.
- Actual qualifying publication remains pending separate shipping. Execution
  stops before phase verification; verification stops before shipping. No
  merge/push that triggers automatic publication is authorized by these plans.
  Last Blade 2 and Phase 10 are not started.
- Next implementation command, after parent plan-check/commit/handoff:
  `$gsd-execute-phase 08 --ws cpu-bus-diagnostic-sdk-alpha`.
  Parent owns current STATE and exact later verification/shipping routing.

## Planning checks recorded

Before revision, all eight installed `frontmatter.validate --schema plan` and
`verify.plan-structure` checks returned valid with no errors/warnings. Each
file ends in `</output>` and contains no continuation sentinel. Static
task/path/wave checking found seventeen tasks, no task over five modified
files, no same-wave file collisions, complete six-requirement ownership and
all twenty D8 decisions in `must_haves.truths`. Existing task file paths are
tracked; five initial new source/doc paths were explicitly declared artifacts.
Every task contains read-first, action, acceptance, automated/fails-when and
reversibility elements. `git diff --check` passed. These are planning checks,
not runtime tests. Parent independently checks and commits exact planning files;
unrelated user edits remain outside this output.

## Revision 1 dispositions and completion contract

| Finding | Required property | Targeted disposition |
|---|---|---|
| research_resolution | Every open question has explicit evidence-based disposition | RESEARCH now marks all four planning dispositions resolved, with owner tasks and stop conditions; matching SM1, payload integrity, actual callbacks and high-water remain UNKNOWN/unmeasured. A1 names canonical info/template, CMake install and existing archive owner. |
| requirement_coverage | DEL-07 stays Pending until qualifying publication and anonymous verification | 08-01-03 produces a small project-local bookkeeping guard before first summary. Every plan overrides generic ready-ids/unconditional/copy-array bookkeeping with requirements-covered and empty requirements-completed during execute, reconciles all six scoped IDs to Pending after generic writes, then read-only checks before metadata commit/handoff. Shipping alone may promote DEL-07 through the existing live receipt verifier with exact intended source/player assets and anonymous published bytes. |
| dependency_correctness advisory | Mutable build producer precedes consumer | 08-06 explicitly depends on 08-05, wave 6. 08-07 stays independently dependent on 08-05, so private acceptance cannot stall public package work. |
| portable/privacy hygiene | No personal execution-context paths | All eight plans use portable @$HOME references. The new phase Markdown artifacts contain no /Users, /home or private temporary-machine paths. |

The generic installed workflow's SUMMARY count and ready-ids are scheduling
facts only, never acceptance evidence. The project guard is necessary because
both installed completion paths otherwise write unsupported Complete rows.
It is produced during execution, not implemented or exercised during planning.
Its production shipping branch delegates live publication/anonymous asset proof
to the existing receipt verifier; unit mocks cannot satisfy that branch.

Concrete per-plan post-bookkeeping commands (substitute the actual 08-NN):

`python3 tools/workflow/phase08_completion.py reconcile --ws cpu-bus-diagnostic-sdk-alpha --stage execute --plan 08-NN`

`python3 tools/workflow/phase08_completion.py check --ws cpu-bus-diagnostic-sdk-alpha --stage execute --plan 08-NN`

For a genuinely blocked plan without a real summary, append
`--allow-missing-summary`; this cannot create a summary or mark its tasks done.
Run the check again after phase aggregation. All six Phase 08 IDs remain
Pending during execute; actual separate verification may complete only its
current evidence-passed subset, excluding DEL-07. A blocked PLAY-01/private
loading branch stays Pending. Every plan retains full frontmatter requirement
allocation for schema/coverage, while summary completion means evidence only.

After separately authorized qualifying shipping, the same helper's
`reconcile --stage shipping --ws cpu-bus-diagnostic-sdk-alpha --plan 08-08
--delivery-receipt <actual-publication-receipt> --source-commit <intended-source>`
may promote only DEL-07 after live verification; the matching `check` must pass.
This is a later boundary command, never an execute task or staging command.
Shipping does not require DEL-07 already Complete: publication is its result.
Do not manufacture a whole-phase passed verdict to enter shipping, update an
old execution summary as if it published, or claim Phase 10 delivered-byte
acceptance. Missing private evidence/publication remain visible in state,
requirements and the handoff. No new user decision or installed-runtime patch
is needed for this truthful project bookkeeping.

Revision checks: all sixteen installed frontmatter/structure validations pass
after the edits. Static checks find eighteen tasks, all six requirement IDs,
all twenty decisions, seven waves, no task over five files, no same-wave source
file overlap, and explicit completion contracts in all eight plans. Seven new
paths (including the planned bookkeeping helper/tests) are declared artifacts;
other task paths are tracked. Personal absolute-path scan found no matches in
phase Markdown; `git diff --check` passed. One attempted text patch matched no
line and changed nothing; corrected edits are reflected above. No runtime
files, builds/tests/frontend/emulator, installed runtime, Git commits or
shipping were executed by this revision.
