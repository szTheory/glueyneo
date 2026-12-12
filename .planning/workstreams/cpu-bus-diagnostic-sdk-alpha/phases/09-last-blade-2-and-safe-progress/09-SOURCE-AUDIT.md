# Phase 09 source coverage, assumptions and planning decisions

Initial planning artifact, 2026-11-01; sequencing revised 2026-11-07 per D9-06. Planning-time status below is historical; current summaries and STATE own completed execution evidence. No build, runtime test, ROM/BIOS/private capture inspection, RetroArch session or Phase 08 campaign was run. All requirements and actual gameplay/continuation acceptance remain pending. Plan structure/schema validation is administrative evidence only.

## Execution dependency and ownership map

| Plan | Wave | Needs | Creates | Checkpoint |
|---|---:|---|---|---|
| 09-01 | 1 | Existing ZIP/BIOS loader, privately supplied selected inputs at execution | Genuine LB2 route, profile/sample/media contract, strict local harness, archive/audio controls | None; missing external input/access blocks actual evidence |
| 09-02 | 2 | 09-01 genuine profile, exact sample extent and baseline identity | Canonical LB2 state/save identity, old snapshot/atomicity and independent native process/isolation evidence | None; a demonstrated new breaking format decision must be escalated before implementation |
| 09-03 | 3 | 09-01/02 implementation and native witness | Completed offline continuation/policy implementation, generated controls/build/review and accurate summary | Complete offline only; actual scope moved intact to 09-05 |
| 09-04 | 4 | Completed 09-01/02/03 public implementation evidence, no live receipts/access | Offline player docs, complete mode-dispatched validator, generated clean/known-bad controls, rights/source gates and review | Stop after explicit --wave 4; no live preflight |
| 09-05 | 5 | Completed 09-04 plus explicit live resume and changed usable keyboard/display/input access | Fresh actual route/audio parents, distinct-process continuation/both SRAM policies and all raw mode validations | Blocking deferred-live entry; no unchanged retry or timer |

Shared source/harness/docs/CMake mutations require sequential waves; no same-wave file overlap exists. Tasks list exact files/read-first/contracts. No phase dependency on Phase 08 is introduced. Phase 08 GUI/campaigns remain owner-stopped and its failed/incomplete/older receipts cannot satisfy Phase 09. LOAD-02's existing MSX archive-layout/native regression checks do not run an MSX gameplay campaign or admit PLAY-01.

The leading tracer spans eleven files because a second genuine cartridge profile crosses six current C/header seams plus CTest, generated regression and actual frontend orchestration. Splitting it into independent header/import/runtime/frontend tasks would violate the required genuine end-to-end tracer before expansion. This is an explicit **task file-count sizing exception for checker review**, not hidden scope reduction; all expansion tasks touch at most five files. Plan 01's projected 62,000 execution tokens include bounded current seam reads, tests, actual route and fix loop; original later estimates were 34,000 / 33,000 / 16,000. Revised 09-04 projects 20,000 and 09-05 24,000 tokens (factor 1, sample_count 0, confidence low). `estimate-calibration` returned factor 1, sample_count 0, confidence low. Estimates are projections, not measured runtime or an execution budget. If the checker requires a smaller decomposition, preserve the real slice and revise the executable grouping; do not replace actual route proof with horizontal setup or silently remove a requirement.

Plan 02's eleven-file aggregate is justified by three separate additive concerns in ordered tasks: native identity/atomic restore (five files), old snapshot/save policy (four), and independent-instance/process witness (four). Shared instance/test files make the union eleven; no task exceeds five files. The 34,000-token estimate remains low-confidence and below budget. This preserves clear ownership and the ordered sequence without concurrent edits to shared state code.

No newly unapproved one-way change is planned. Existing schemas/API/ABI preservation and privacy are locked decisions. Adding profile/config meaning is rated costly, internal resolver/observer work reversible. A newly demonstrated state-format/public-ABI break requires an immediate decision checkpoint before implementation, with evidence and migration alternatives; it is not preapproved here. No package installation is planned; existing audited pins remain fixed.

## Multi-source coverage audit

Every row is planned coverage, not completed implementation.

| SOURCE | Item | Plan / task | Status |
|---|---|---|---|
| GOAL | Ordinary selected LB2 ZIP→genuine machine→bounded P1 match→fresh RetroArch restore while existing profiles remain usable | 09-01-01; 09-02-01..03; 09-03 offline; 09-05-02..03 actual | COVERED |
| GOAL | Both selected layouts, verified renames/unambiguous extra revisions; explicit ambiguous/incompatible rejection | 09-01-02 | COVERED |
| GOAL | Title/start→selection→active match, movement/attack, coherent video and representative sound | 09-01-01, 09-01-03 | COVERED |
| GOAL | Fresh-process guest/video/PCM/time and both declared SRAM policies | 09-03 offline harness; 09-05-03 actual | COVERED |
| GOAL | Separate identities, wrong-game atomic rejection, valid older snapshots | 09-02-01..02 | COVERED |
| GOAL | MSX/GNFX/GNMV loading/progress and per-instance isolation | 09-01-02; 09-02-02..03; 09-04-02 | COVERED |
| REQ | LOAD-02 | 09-01; 09-04 | COVERED |
| REQ | PLAY-02 | 09-01; 09-03/04 offline; 09-05-02 actual refresh | COVERED |
| REQ | FRONT-04 | 09-02 native; 09-03/04 offline; 09-05-03 actual final owner | COVERED |
| REQ | STATE-05 | 09-01; 09-02; 09-03; 09-04 | COVERED |
| CONTEXT | D9-01 selected P1 Kaede vs P2 Moriya; RIGHT 8 / neutral 1 / A 1 / neutral 30 guest frames; fixed 3600-guest-frame ceiling; ordinary stage/default recorded privately; semantic first-exchange proof remains execution-gated | 09-01-01; 09-03-01 | COVERED |
| CONTEXT | D9-02 match music + P1 sound, matched omitted action, callback-only claim | 09-01-03; 09-04-01 | COVERED |
| CONTEXT | D9-03 neutral completed-frame capture, same pinned inputs fresh process, fixed suffix/independent witness, both SRAM modes/autosave off | 09-02-03; 09-03 offline; 09-05-03 actual | COVERED |
| CONTEXT | D9-04 selected later revision, full pinned identity, aliases/unambiguous merge, competing images/roles reject, no order/basename choice or catalogue | 09-01-01..02 | COVERED |
| CONTEXT | D9-05 separate identity domains, atomic incompatible restore, old snapshots/routes and serialization retained | 09-02-01..03; 09-04-01..02 | COVERED |
| RESEARCH | Pinned MAME/FBNeo 14-member later lastbld2 map, transforms and shared board roles | 09-01-01 | COVERED |
| RESEARCH | Eight existing role vocabulary, GNMV v3, additive profile/config under existing ABI/state meanings | 09-01-01; 09-02-01 | COVERED |
| RESEARCH | Exact LB2 70 MiB role total, 16 MiB samples and 48 MiB sprite role; old MSX 64 MiB cap retained | 09-01-01..02 | COVERED |
| RESEARCH | Whole-container validation, digest-confirmed candidates/aliases, unknown safe extras, unique complete image and bounded work | 09-01-02 | COVERED |
| RESEARCH | Raw/member/entry/expansion/comparison/output limits, checked arithmetic, decompression, scratch, old/new allocation coexistence | 09-01-01..02 | COVERED |
| RESEARCH | Standard cartridge banks and fallback, MSX-only protection dispatch | 09-01-01 | COVERED |
| RESEARCH | Deterministic guest clock/input order, no host pacing/device/filesystem dependency | 09-01-01; 09-02-03 | COVERED |
| RESEARCH | YM2610 sample range at creation and staged restore rebind | 09-01-01; 09-02-01 | COVERED |
| RESEARCH | Sustained active-match PCM, matched action omission, explicit sample/frame/encoding/prefix evidence | 09-01-03 | COVERED |
| RESEARCH | Full GNST capture/validation/staged commit, cached capacity, separate state/save/replay/ABI, old bytes | 09-02-01..02 | COVERED |
| RESEARCH | Independent instance/process witness, future guest/video/PCM/time and native save ownership | 09-02-01..03; 09-03-01..02 | COVERED |
| RESEARCH | Actual fresh RetroArch process differs from native replay/same-process state analog | 09-03 offline harness; 09-05-03 actual | COVERED |
| RESEARCH | Strict private receipt/path/current-source boundary, synthetic public fixtures and preserved failures | 09-01-01; 09-03-01..02; 09-04-02 | COVERED |
| CONTEXT | D9-06 completed offline 09-03, runnable offline 09-04, deferred actual 09-05, no unchanged access retry/timer, unchanged Phase 08/10 gates and unstarted seed | 09-03 SUMMARY; 09-04; 09-05-01..03; STATE/ROADMAP/checkpoint | COVERED |
| RESEARCH | Existing C17/CMake/CTest/zlib/YMFM/Unity, no new packages or framework | Every plan | COVERED |
| RESEARCH | Validation Wave 0 gaps, registration, --no-tests=error and measured feedback cost | 09-01-01..02; 09-02-01; 09-03-01; 09-04-02; 09-VALIDATION.md | COVERED |
| RESEARCH | ASVS 5.0.0 L1 hostile archive/state/private-output threats and high-threat blocking | All per-plan threat registers | COVERED |
| RESEARCH | Unsupported peripherals/opcode coverage encountered by chosen route require focused evidence; no invented hardware truth | 09-01-01 bounded diagnosis/repair; every acceptance claim | COVERED |

All four source types are audited; zero unplanned in-scope items. Deferred ideas and Phase 08/10 final owners are excluded, not silently dropped.

## Flagged spec-less edge assumptions — no probe resolution claimed

The incoming probe identified ten UNRESOLVED items; no edge was resolved. These remain explicit plan assumptions until actual implementation evidence dispositions them.

| ID | Requirement / category | Concrete case and task | Status |
|---|---|---|---|
| E09-01 | LOAD-02 empty | Zero entries, empty required roles and safe empty extras; 09-01-02 | UNRESOLVED |
| E09-02 | LOAD-02 encoding | ASCII/UTF-8 flags, non-ASCII/unsafe names, fixed diagnostics; 09-01-02 | UNRESOLVED |
| E09-03 | PLAY-02 adjacency | Adjacent movement/attack/release completed-frame sampling; 09-01-01/03 | UNRESOLVED |
| E09-04 | PLAY-02 empty | No-input, missing video/empty PCM not active-play proof; 09-01-01/03 | UNRESOLVED |
| E09-05 | PLAY-02 encoding | Input masks, pixel/PCM layouts, exact lengths; 09-01-01/03 | UNRESOLVED |
| E09-06 | PLAY-02 ordering | Ordered title/selection/match and action/release observations; 09-01-01/03 | UNRESOLVED |
| E09-07 | FRONT-04 idempotency | Duplicate/repeated state requests and stale CLI/receipt behavior; 09-03-01/02 | UNRESOLVED |
| E09-08 | FRONT-04 concurrency | GUI/invocation/progress ownership and autosave off during state operations; 09-03-02 | UNRESOLVED |
| E09-09 | STATE-05 idempotency | Repeated capture/query/rejected restore versus successful restore lineage; 09-02-01/02 | UNRESOLVED |
| E09-10 | STATE-05 concurrency | Independent owners may run concurrently; same-instance APIs remain single-threaded/non-reentrant; 09-02-03 | UNRESOLVED |

Equality: 10 incoming = 10 flagged = 0 resolved + 0 dismissed + 10 unresolved. Merely adding test instructions does not resolve the probe.

## Research assumptions and exact-value policy

| Research item | Planning choice / evidence needed | Task |
|---|---|---|
| A1 | Fixed planning target P1 Kaede/P2 Moriya; ordinary stage/default recorded privately, selector mechanics recorded from first authorized route. Reachability remains unverified; halt for a decision checkpoint before changing the pair | 09-01-01 |
| A2 | Fixed 3600-guest-frame ceiling; timeout remains failure/blocked evidence and requires halt/decision checkpoint before changing the ceiling. The 180-second child safety timeout is an unmeasured finite planning value, not a performance claim | 09-01-01; 09-03-01 |
| A3 | Chosen finite targets: 134 MiB selected expanded union and 1920 comparisons; boundary/allocation tests must validate supported layouts, old caps and coexistence. Buffer equations are not measured RSS | 09-01-02 |
| A4 | Current v3/eight-role and GNST five-section shape can represent LB2 additively; profile 0x4c42324d/config 3 are planned identities, not existing accepted bytes | 09-01-01; 09-02-01 |
| A5 | Existing YMFM with profile-derived creation/rebind sample extents suffices; generated boundary and actual PCM evidence required | 09-01-01; 09-02-01 |
| A6 | One selected action/control window distinguishes action-correlated PCM from music; no physical-audibility inference | 09-01-03 |
| A7 | Candidate 120 music frames / nonzero sample per 30-frame block / 30 action frames; calibrate/freeze before acceptance, retain failed results | 09-01-03 |
| A8 | Fixed RIGHT 8 / neutral 1 / A 1 / neutral 30 guest frames; semantic visible effects/input release remain unverified. Halt for a decision checkpoint before changing the selected schedule | 09-01-01 |

The six planning dispositions and exact task owners are recorded in 09-RESEARCH.md's Research Resolution and Execution-Gated Evidence table; no planning decision remains unowned. The private supplied payload/rights, actual route reachability/effects, allocation behavior, hardware correctness, PCM threshold sufficiency and old-writer continuation remain unverified. Pair, active-match schedule and frame ceiling are selected now; selector mechanics, semantic predicates and empirical acceptance are recorded only in authorized execution. Unavailable input/access is blocked evidence. No new BIOS acquisition, title substitution, roster/stage/full-game scope or compatibility break is authorized by an assumption.

## Prohibition probe — recall then precision

No SPEC/PROHIBITIONS source exists. For each requirement the recall question was: **What could this feature silently become that the author would not want, but the spec does not forbid?** The candidates below are deliberately broad; precision keeps product-specific privacy/value/transparency boundaries, refers security canon to the threat registers and drops ordinary correctness items already owned by tests/edges.

| Requirement | Recall candidates (ten each) |
|---|---|
| LOAD-02 | Distribute/download private game or BIOS; publish supplied media identity/path; traverse archive paths; accept forged metadata; expand without bound; leak temporary buffers; wrong error code; partial output on failure; empty-list crash; order-dependent candidate result |
| PLAY-02 | Substitute easier title/attract output for LB2 play; imply full roster/hardware/device audibility from bounded callbacks; forge receipt; expose private captures; unbounded child execution; retain held input; wrong pixel format; empty PCM; skip a checkpoint; wrong frame ordering |
| FRONT-04 | Represent continuation/hybrid SRAM as durable game save or crash safety; use personal progress as scratch; read arbitrary state paths; trust corrupt state; leak private state; lose child ownership; accept stale output; forget autosave setting; reject repeated CLI badly; omit suffix bytes |
| STATE-05 | Relabel old snapshots/disable serialization to hide compatibility gaps; collapse host durable-save/public ABI claims into successful state import; accept hostile nested state; disclose another instance's data; unchecked allocation; fail to clean up; mutate failed outputs; report wrong capacity; mishandle repeated query; race one instance |

| Requirement | Precision kept product prohibitions (two each) | Canon referral (three each) | Routine drop (five each) |
|---|---|---|---|
| LOAD-02 | P09-01, P09-02 below | Traversal, forged metadata, resource abuse→T-09-01/02 and secure-phase | Cleanup, error code, partial output, empty-list behavior, candidate ordering→09-01-02 edge/contract tests |
| PLAY-02 | P09-03, P09-04 below | Forgery, capture disclosure, child resource abuse→T-09-04/05/15 and secure-phase | Held input, pixel format, empty PCM, checkpoint/order correctness→09-01-01/03 |
| FRONT-04 | P09-05, P09-06 below | Arbitrary state path, corrupt state, private state leakage→T-09-06/11/13 and secure-phase | Child cleanup, stale output, autosave value, repeat CLI, suffix bytes→09-03-01/02 |
| STATE-05 | P09-07, P09-08 below | Nested hostile state, cross-instance disclosure, allocation abuse→T-09-07/09 and secure-phase | Cleanup, output mutation, capacity, repeated query, same-instance race→09-02-01..03 |

Canon security issues are not minted as bespoke prohibitions; they are covered by the explicit ASVS/STRIDE registers and eventual `$gsd-secure-phase` enforcement. No ESLint step is applicable to this C/Python project.

| ID | Requirement | Statement | Category | Status | Verification | Planned enforcement |
|---|---|---|---|---|---|---|
| P09-01 | LOAD-02 | Must not distribute or automatically acquire commercial game/BIOS bytes to make the loader convenient. | values/privacy | resolved | see [Prohibition resolution](#prohibition-resolution-2026-12-12) | No network/acquisition path; generated fixtures only; task 09-04-02 known-bad private-asset/source subject plus rights check; independent review |
| P09-02 | LOAD-02 | Must not publish supplied private media identities/locations or derived capture evidence through public receipts, tracked files or CI. | privacy | resolved | see [Prohibition resolution](#prohibition-resolution-2026-12-12) | Dedicated clean/leaking public-summary subjects and exact fixed schema tests in 09-04-02 |
| P09-03 | PLAY-02 | Must not replace the required genuine LB2 active-match result with another title, attract mode, metadata or synthetic fixture output. | transparency | resolved | see [Prohibition resolution](#prohibition-resolution-2026-12-12) | Actual profile/ordered semantic route requirement with substitute-title/attract-only known-bad receipts, 09-01-01 and 09-04-02 |
| P09-04 | PLAY-02 | Must not market bounded first-exchange callback PCM as full-game/roster/stage/hardware or physical-audio qualification. | transparency | resolved | see [Prohibition resolution](#prohibition-resolution-2026-12-12) | Bounded claim fields, unsupported-claim known-bad public summary and independent doc review, 09-01-03/09-04 |
| P09-05 | FRONT-04 | Must not describe historical/hybrid emulator continuation as the game's own durable save, crash durability or native GNSV acknowledgement. | transparency | resolved | see [Prohibition resolution](#prohibition-resolution-2026-12-12) | Distinct policy/type fields and conflated-policy known-bad subject plus doc review, 09-03-02/09-04-02 |
| P09-06 | FRONT-04 | Must not overwrite personal game progress or input archives while proving state operations. | user value/privacy | resolved | see [Prohibition resolution](#prohibition-resolution-2026-12-12) | Isolated paths, immutable input and progress sentinels, known-bad shared/personal-root subject, 09-03-02/09-04-02 |
| P09-07 | STATE-05 | Must not relabel accepted older snapshots or disable serialization to conceal incompatible implementation. | user value/transparency | resolved | see [Prohibition resolution](#prohibition-resolution-2026-12-12) | Parent-writer old bytes and continuation, nonzero serialization, known-bad old-snapshot/disabled-state evidence, 09-02-02/09-04-02 |
| P09-08 | STATE-05 | Must not collapse board/media/config/state/replay/save/public-ABI compatibility claims into a single successful restore result. | transparency | resolved | see [Prohibition resolution](#prohibition-resolution-2026-12-12) | Independent compatibility fields/cross-profile rejection and missing-domain known-bad subject, 09-02-01/09-04-02 |

No prohibition is marked resolved/test before its fail-first mechanical check exists. Execution must retain these items and resolve by actual specific test or documented judgment review; an unresolved boundary cannot silently pass completion. Public mechanical enforcement is placed in `tests/libretro/test_lb2_frontend.py` and the real receipt validator; no incompatible Node wrapper/dependency is introduced solely to claim a green producer.

Plan 09-04 carries all eight identical statements in flat scalar `must_haves.prohibitions` entries (`status: unresolved`, `verification: null`). Task 09-04-02 enumerates each ID/status with its dedicated clean/known-bad control and exact verification owner, using its focused `libretro_lb2_route_contract` / `libretro_lb2_fresh_process_contract` command plus rights/documentation checks and the named upstream evidence tasks. No check descriptor or test-tier resolution is asserted before execution.

No-silent-drop equality: 40 recalled = 8 kept + 12 canon referrals + 20 routine drops. Kept lifecycle: 8 applicable = 0 resolved + 0 dismissed + 8 unresolved. Planned evidence is not completed enforcement.

## Prohibition resolution (2026-12-12)

All eight kept prohibitions are resolved by their dedicated clean/known-bad control and, where the prohibition is live-dependent, the current-source actual Phase 09 campaign. The original plan rows above are retained as the planning record; this section is the execution disposition. No acceptance criterion was relaxed.

| ID | Status | Verification |
|---|---|---|
| P09-01 | resolved | `test_prohibition_p09_01_manifest_has_no_download_or_distribution_input`, `test_manifest_rejects_media_outside_private_retained_inputs`, `test_manifest_accepts_only_the_explicit_admitted_baseline_bios_path`; the loader/validator have no network or acquisition path; `python3 tools/verify_playable.py --check-docs` passes; the actual campaign read only preserved private inputs. |
| P09-02 | resolved | `test_input_compatibility_child_artifacts_are_private_before_receipting`, `test_frontend_environment_uses_private_storage_and_no_inherited_credentials`, `test_public_outcome_is_a_fixed_three_value_contract`; the `tests/tools/test_verify_playable.py` private-path redaction and claim gates pass; no private media identity, location or capture appears in tracked files or public CI. |
| P09-03 | resolved | `test_title_visual_classifier_accepts_lb2_logo_and_rejects_attract_and_black`, `test_route_receipt_requires_capture_bound_active_hud_evidence`, `test_route_receipt_requires_startup_witness_and_frame_indexed_selector_inputs`; the actual route receipt binds the genuine LB2 profile and the ordered semantic route. |
| P09-04 | resolved | `test_claim_gate_limits_are_documented_and_pinned`, `test_claims_appended_after_the_generated_block_are_rejected`, `test_live_guide_has_no_outside_block_claims`; `docs/audio-contract.md` limits the claim to submitted callback PCM; the actual audio receipt records callback PCM only. |
| P09-05 | resolved | `test_policy_validator_accepts_historical_and_preserve_current_independently`, `test_policy_validator_rejects_same_sram_autosave_and_wrong_hybrid`, `test_policy_validator_rejects_each_independent_output_channel_mismatch`; `docs/native-save.md` separates emulator continuation from durable saves; the actual policies receipt records distinct historical/current outcomes with autosave 0. |
| P09-06 | resolved | `test_state_capture_destination_rejects_reused_private_file`, `test_fresh_private_file_reader_requires_stable_owner_only_regular_file`, `test_manifest_rejects_group_or_world_readable_private_directory`; actual policy writes stay inside isolated owner-only output roots and the retained inputs are revalidated by identity before each load. |
| P09-07 | resolved | `libretro_mvs_state_contract` loads the generated parent-writer MSX snapshot and continues; `sdk_state_controls` and `sdk_state_identity` retain nonzero serialization and reject relabeled or incompatible state; the actual continuation uses the current writer/format. |
| P09-08 | resolved | `test_route_receipt_keeps_guest_sample_and_video_sequence_domains_separate`, `test_policy_source_identity_separately_binds_public_writer_and_native_runner`, `sdk_state_identity`, `sdk_state_hostile`, `libretro_mvs_state_rejection`; board/media/config/state/replay/save/public-ABI compatibility remain independent fields and cross-profile restore rejects without mutation. |

Kept lifecycle after resolution: 8 applicable = 8 resolved + 0 dismissed + 0 unresolved. Evidence bindings for the live-dependent items are the receipts and private results recorded in [09-05-SUMMARY.md](09-05-SUMMARY.md) and [09-VERIFICATION.md](09-VERIFICATION.md).

## Pattern reuse and deviations

The 22 tracked analogs in 09-PATTERNS.md are reused by ownership, candidate/commit, endian state, private input, callback and CMake test patterns. `src/host/mvs_archive.h` and `tools/mvs/mvs_import.c` remain read-first consumers because the existing buffer/status API and CLI can carry the new selected profile without a required interface change. If a tested bound actually requires an edit, record its exact consumer impact as an execution deviation.

Two new source paths are justified: `tools/mvs/qualify_local_lb2.py` keeps LB2's profile/schedule/receipt ownership independent from stopped MSX campaign constants, and `tests/libretro/test_lb2_frontend.py` gives the new route/state/evidence cases a narrow public recurring suite. Both compose existing helpers; neither creates a second emulator/archive framework or infers frontend proof from native replay. Existing SDK fresh-process analog remains native-only; Plan 03 implements the frontend process boundary offline and Plan 05 supplies its actual evidence. `src/sdk_private.h` is an additional grounded seam because explicit profile-owned sample extents cross the private sound creation interface. No external library choice, dependency install or pin change is needed.

## Administrative validation and handoff

Validate all five files with installed `frontmatter.validate --schema plan` and `verify.plan-structure`, inspect closing output tags, run `git diff --check`, then let the separate checker assess scope, source fidelity and runnable commands. The revised ROADMAP/STATE/checkpoint preserve routing; this replan is explicitly uncommitted. The orchestrator owns independent review and any later authorized scoped commit. Planning does not build or execute any listed verify command.

After accepted planning, the next named step is `$gsd-execute-phase 09 --wave 4 --ws cpu-bus-diagnostic-sdk-alpha`. It selects only offline 09-04 and excludes actual 09-05; no implementation test or access preflight runs in this planning task. Preserve the separate user/model boundary and Phase 08 stop.


## Revised evidence ownership (2026-11-07)

Every original in-scope row remains COVERED; scheduling changes no acceptance criterion. Earlier 09-03 references to implementation/generated controls remain valid. Every actual fresh-process/policy evidence owner formerly in 09-03 is now 09-05-03, with fresh actual route/audio parents in 09-05-02. Plan 09-04 proves production-validator correctness using generated clean/known-bad inputs only and cannot promote actual outcomes. Its live-dependent P09-03/05/06 dispositions remain unresolved until matching 09-05 raw evidence; generated negative controls alone never close actual acceptance. Historical 09-01/02 summaries retain original admissions/identities. No deferred idea or host-pacing work is added; Phase 08 GUIHOLD and Phase 10 dependencies remain intact.
