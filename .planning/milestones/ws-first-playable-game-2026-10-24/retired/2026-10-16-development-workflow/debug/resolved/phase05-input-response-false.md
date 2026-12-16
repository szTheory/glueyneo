---
status: resolved
trigger: "Phase 05 input-response false positive"
created: 2026-10-15
updated: 2026-10-15
workstream: first-playable-game
---

## Current Focus

hypothesis: Confirmed missing BIOS P1 semantic guard; repaired source excludes an unindicated timeout while retaining a documented BIOS P1 Start transfer indication.
test: Complete final Debug34 and ASan4 affected checks, independent focused review, then bind committed source rights and run exact owning G3/public-content/docs gates.
expecting: Synthetic positives retain indication; ignored-input timeout, stale/clear/cart/epoch/word-lane controls stay negative as specified; selected acceptance remains unattempted.
next_action: Manager finalizes continuity/archive for this completed debug repair and pauses before the user-invoked execute resume; no further runtime work in this step.

bug_class: Bohrbug (deterministic invalid transition / contract mismatch)
known_pattern_candidate: none; durable knowledge base has no matching protocol false-positive resolution
SBFL: skipped; no per-test failing/passing coverage spectrum is available
candidate_causes: code (host-edge-only predicate); data (source permits timeout entry); environment (input delivery lost)
and_gate: yes; the unsound code predicate and documented alternate entry path jointly permit the false claim; environment is not required
next_action_detail: Source fb5078a and rights800e49f are committed; final docs, exact G3 and HEAD public-content gates pass. Independent review and amendment/rights re-review are clean.

reasoning_checkpoint:
  hypothesis: Host-edge ordering causes a timeout entry to be called an input response because the observer ignores the documented BIOS_START_FLAG semantic indication.
  confirming_evidence:
    - SDK Debug mvs_board_behavior fails at timer_progress.player_start_after_input == 0; the timer guest polls both registers, ignores results, then enters PLAYER_START.
    - Fetched S29 revision9009 explicitly defines BIOS_START_FLAG $10FDB4 P1 bit0 as active-high indication of the player who pushed Start.
  falsification_test: A timeout-only entry without a fresh BIOS P1 flag still reporting response would refute the repaired predicate.
  fix_rationale: Require a BIOS-origin asserted P1 indication written after the Start edge; invalidate on later writes, stale epochs, and cart writes. This uses a source semantic discriminator rather than interpreting reads as causality.
  blind_spots: Community documentation is not original-hardware evidence; selected BIOS behavior and sufficiency of this conservative predicate remain unqualified without an authorized selected run.
  candidate_causes:
    - code: missing semantic indication guard
    - data: source-documented title-timeout alternate path
    - environment: lost input delivery (unnecessary for deterministic reproduction)
  and_gate: yes; host-edge-only code plus alternate timeout entry jointly cause the false-positive.

## Symptoms

expected: Timeout-only PLAYER_START must never establish an input response; successful input evidence must match its actual supported claim.
actual: Attract entry, ordered coin/Start host edges, then a PLAYER_START fetch set player_start_after_input and emit input_response observed and the adapter response log even if timeout caused the fetch.
errors: Independent Plan 05-14 review CR-01 is BLOCKER; D-07 source gate halted Plan 05-14. No crash is reported.
timeline: Introduced by Plan 05-14 implementation after base 2eeb938; still present at debug entry e2c9d33. Documentation was narrowed, runtime was not repaired.
reproduction: Synthetic-only counterexample from 05-14-REVIEW.md; implement and execute a guest that polls but ignores coin/Start values and later enters PLAYER_START by timeout. No selected media or app run is authorized by this debug step.

## Evidence

- timestamp: 2026-10-15
  checked: First post-source-commit exact G3 at e0eb2bd and current rights/docs gates.
  found: --check-docs passed. Exact G3 rejected a duplicated existing public fixture member literal in the new timeout test call; no predicate was changed. Reusing the same original synthetic auxiliary members removes the needless duplicate. Affected importer positive39/39 and mutation23/23 pass2/2 (8.85s) after this cleanup.
  implication: Amend only the fresh local source commit through manager coordination, retain this failed receipt, rebind rights and rerun exact gates. The initial all-refs public scan was outside the owning HEAD-only history scope and found pre-existing unrelated-history paths; the required HEAD-only scan remains mandatory.

- timestamp: 2026-10-15
  checked: Final source worktree Debug34, ASan4, live source command, independent focused review and predicate revert/reapply.
  found: Debug34/34 pass147.05s (runner177/177, positive39/39, mutation23/23); ASan4/4 pass69.31s; source141rows pass. Independent report has no Critical/Warning/Info. The no-guard mutant failed timer-negative0/1; exact restored bytes pass1/1.
  implication: Runtime CR-01 repaired for the documented source-semantic BIOS P1 indication; committed rights/current-revision content/docs/G3 gates remain before terminal coordination.

- timestamp: 2026-10-15
  checked: Candidate worktree public-content scan.
  found: Expected rights-digest failure after two synthetic test source edits; scanner stops at that mismatch.
  implication: Bind both rows to manager-coordinated source commit, then rerun full scanner; this provisional failure is not a final negative scan.

- timestamp: 2026-10-15
  checked: Executable synthetic timer negative control; sdk-debug mvs_board_behavior.
  found: RED, 0/1; fails at timer_progress.player_start_after_input == 0 after actual guest polls of both input registers and timer-driven PLAYER_START.
  implication: CR-01 reproduced independently of lost inputs; existing positive native fixture also repeatedly calls PLAYER_START without depending on input and must be corrected.

- timestamp: 2026-10-15
  checked: S29 raw wiki revision9009 fetched through check_sources.fetch_wiki.
  found: BIOS_START_FLAG $10FDB4.b indicates players who pushed Start, active high, P1 bit0. Direct rendered-page fetch returned403; existing revision API succeeded.
  implication: Add a digest-bound excerpt row and conservative fresh BIOS-write predicate; preserve selected acceptance as unestablished.

- timestamp: 2026-10-15
  checked: Plan 05-14 independent review, current STATE and entry repository identity.
  found: CR-01 remains open; PLAYER_START timeout behavior is source S29. Entry HEAD e2c9d33 on docs/first-playable-game-milestone; no staged changes; three unrelated local paths preserved.
  implication: Repair and meaningful negative-control evidence are required; passing existing synthetic tests does not establish causality.

## Eliminated

- hypothesis: Ordered guest reads alone distinguish the start path.
  evidence: A timer guest can read both asserted registers and discard the values before entering PLAYER_START.
  timestamp: 2026-10-15

- hypothesis: Selected-media game acceptance or credit deduction must be proved to repair the original BIOS-transfer observer contract.
  evidence: Original Plan05-14 truth and Task1 define the BIOS PLAYER_START transfer; S29 separately describes game rejection and credit deduction after return. Independent reviewer confirmed the narrower semantic contract.
  timestamp: 2026-10-15

## Resolution

root_cause: The observer inferred an input response from host-edge ordering plus PLAYER_START, despite S29 permitting the same entry on title timeout. The existing qualifier positive fixture also entered PLAYER_START without depending on input.
fix: Require a fresh BIOS-origin P1 BIOS_START_FLAG indication after the latest ordered host coin/Start edges before PLAYER_START. Invalidate stale, cleared and cartridge-written indications. Rename the unreleased public field and adapter log to P1 start indication, retain the bounded report contract and original wrapper acceptance, and replace the false positive fixture with input-dependent guest code.
oracle_type: derived (source-semantic BIOS_START_FLAG and entry protocol, S29/S29b); timeout control is metamorphic with respect to ignored input values
verification:
  target_test: {result: pass, detail: timer-negative RED without guard and GREEN with guard}
  mutation_check: {result: pass, mutant_killed: true, detail: manually removed only flag-epoch conjunct; no Stryker configured for C}
  no_op_deletion: {result: pass, deletion_justified_by_rca: false, detail: additive semantic guard with positive behavior retained}
  adjacent_tests: {result: pass, suites_run: [sdk-debug affected34/34, sdk-asan-ubsan affected4/4, final_fixture_cleanup2/2], detail: Debug147.05s and ASan69.31s; qualification_runner177/177; fixture cleanup8.85s}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true}
  guardrail_verdict: accepted
  committed_source: fb5078a25b29b232aa619a3bcdeeb94ccd737e4b
  committed_rights: 800e49f8385203a08fc56c09faa073c59314e6eb
  final_docs: pass at800e49f
  final_exact_G3: pass at800e49f;214commits;196media_digests;49media_names;0guest_PCs;unchanged_predicates
  final_public_content: pass at800e49f;HEAD_history_scope;3817history_objects;138source_files;50rights_rows;zero_findings
  independent_review: clean;zeroCritical;zeroWarning;zeroInfo;source_fixture_amendment_and_rights_rechecks_complete
files_changed: [include/glueyneo/glueyneo.h, src/instance.c, src/mvs/mvs_protocol.c, src/sdk_private.h, src/libretro/libretro_core.c, tests/mvs/test_mvs.c, tests/mvs/test_mvs_qualification.py, tools/mvs/mvs_qualify.c, docs/mvs-media.md, docs/rights-inventory.md, active plans05-14/15, active STATE/ROADMAP, phase05VALIDATION/DEBUG-REVIEW, debug knowledge-base/resolved session]
debug_cycles: 3 (initial executable RED; semantic repair/guardrail/independent review; fixture-content cleanup/review and committed gates)
why_not_caught: Existing board and native qualifier tests encoded the same host-ordering assumption; the native positive fixture entered PLAYER_START independently of input. No timeout negative oracle existed. Live source gates checked citation identity but did not test semantic sufficiency; independent review caught the mismatch.
recurrence_guard: tests/mvs/test_mvs.c check_start_input timer-negative and check_start_flag_controls; callback timer-negative; tests/mvs/test_mvs_qualification.py test_synthetic_handoff_reaches_attract_start_through_real_qualifier positive plus timer-negative; manual removal of flag conjunct killed by timer assertion.

## Prevention

Code branch: Why did timeout become response? Entry plus host edges was the
entire predicate. Why was that insufficient guard accepted? Tests used the
same ordering assumption, including a qualifier positive that ignored input.
Why could those tests pass? There was no independently controlled timeout
negative. The repaired tests vary input dependence while preserving entry and
asserted reads, and a manual predicate mutant verifies that they reject the
missing semantic guard.

Data/source branch: Why can the same entry occur without Start? S29 documents
title expiry as an alternate caller. Why did fetched evidence not prevent the
inference? The fetch gate proves revision/excerpt identity, not the meaning of
an implemented predicate; the adjacent BIOS_START_FLAG discriminator was not
modeled. S29b and the fresh BIOS-origin indication predicate now capture that
source contract, with explicit limitations and independent semantic review.
Environment/input-delivery loss was ruled out as necessary: the timer failure
is deterministic even while inputs are delivered and read. Both code and
documented alternate-entry data contributed (AND-gate).

The existing board/import contract gates should have caught this class but
lacked the alternate-path oracle. The verified timer, flag-boundary, callback
and real-qualifier assertions listed in recurrence_guard are the prevention
artifacts. They preserve positive behavior and distinguish a protocol
indication from game/credit acceptance. MemPalace is unavailable in this
runtime; the append-only local knowledge base is the durable recall fallback.

## Contract Decision

The original Plan05-14 requires a source-verified BIOS-to-cartridge response,
not post-return game acceptance or credit deduction. S29b provides the missing
semantic P1 Start indication. Keep input_response observed/not_observed for
that exact bounded protocol response and preserve the wrapper's observed
acceptance predicate. A constant unestablished token would unnecessarily make
that original predicate impossible; it was considered and rejected. Reads plus
ordering remain insufficient. Arbitrary BIOS code can lie about flag semantics;
no generic dynamic observer proves causal dependency of arbitrary guest code.
The implementation assumes the documented BIOS flag contract, does not modify
guest behavior, and may conservatively miss BIOSes that write outside the
observed interval. Selected-media response and GAME-02 remain unestablished
because this debug step runs synthetic media only. Independent review confirmed
this reconciliation against the original truth, Task1, D-07 and T-05-52; the
retained threat status and phase/plan acceptance remain unchanged.

## Scope and Continuity

- Required reading: `.planning/PROJECT.md`, `.planning/METHODOLOGY.md`, active workstream STATE/REQUIREMENTS/ROADMAP, `phases/05-selected-mvs-boot/05-14-PLAN.md`, `05-14-REVIEW.md`, `05-VALIDATION.md`, and `docs/mvs-media.md` source S29 and actual input rows S27..S30c.
- User authorized finding and fixing this defect in the current named debug step, including routine commits, regression checks and independent review. Do not ask again whether to fix or confirm machine-observable test output.
- Keep Plan 05-14 and Phase 05 incomplete until their actual acceptance is established. No fabricated SUMMARY, selected qualification, next plan execution, frontend launch, hosted action or step auto-chain.
- C1..C47 immutable, 50 total observation cap, MAX_RUN_CHUNKS 256, C50 R23 no-run, exact current G3, source/security gates unchanged. No C48+ here.
- Original and C47 exact failure causes remain independently UNKNOWN.
- Protect unrelated `.planning/config.json`, `.planning/preparation/2026-10-04-gsd-verification-loop.md`, `.planning/preparation/2026-10-09-sibling-lessons.md`; entry identities are retained in a private temporary snapshot. Never commit those unrelated files or the snapshot.
- A timeout-path counterexample must remain negative even when the guest reads the asserted inputs. Reads plus ordering alone cannot establish causality. Prefer a source-supported semantic discriminator when possible; otherwise ensure public/runtime/report claims are explicitly temporal, preserve input acceptance as unestablished, and record the remaining contract decision honestly.
- Preserve historical receipts and append fresh evidence. Bind changed source/fixture paths in rights inventory. Run affected current-revision checks, independent diff review and the exact owning G3/public-content gates without weakening predicates. Installed runtime is @opengsd/gsd-core 1.16.0.
