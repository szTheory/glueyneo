---
phase: 05-selected-mvs-boot
plan: 05-14
reviewed: 2026-10-15T21:47:23Z
depth: deep
base: e2c9d33b5f4ee7df652c6fac08d8219742006b08
source_commit: fb5078a25b29b232aa619a3bcdeeb94ccd737e4b
source_revision_status: final amended source and rights independently verified
scope: committed debug repair and directly affected interface and evidence deltas
files_reviewed: 20
files_reviewed_list:
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/sdk_private.h
  - src/mvs/mvs_protocol.c
  - src/libretro/libretro_core.c
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - docs/mvs-media.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-15-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-SECURITY.md
  - docs/rights-inventory.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
  - .planning/debug/resolved/phase05-input-response-false.md
  - .planning/debug/knowledge-base.md
  - .planning/workstreams/first-playable-game/STATE.md
  - .planning/workstreams/first-playable-game/ROADMAP.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-DEBUG-REVIEW.md
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
selected_acceptance: unestablished
---

# Plan 05-14: Focused Debug Repair Review

## Narrative Findings (AI reviewer)

No additional BLOCKER or WARNING identified in the bounded debug repair. The final reviewed source commit is `fb5078a25b29b232aa619a3bcdeeb94ccd737e4b`, against the recorded base; the addenda below cover rights/evidence follow-up and the fixture-only amendment. This is not Phase 05 acceptance. The historical `05-14-REVIEW.md` remains intact.

### CR-01 reconciliation

The repaired predicate requires an accepted attract entry, distinct ordered host coin/P1 Start edges, a subsequent BIOS-region guest write asserting P1 bit 0 of `BIOS_START_FLAG`, and a later PLAYER_START fetch. Pre-input flags do not qualify. Clears and non-BIOS writes invalidate the candidate; another Start edge requires another indication. Aligned word writes use the high byte, matching the flag's byte address. Host test writes do not enter the guest observer. The result latches a qualifying historical transfer until successful load/reset; it does not describe the current RAM flag indefinitely.

The reviewer independently fetched NeoGeo Development Wiki PLAYER_START revision 9009 using the tracked source fetcher. It explicitly documents the title-timeout alternative and identifies `$10FDB4.b` as the active-high indication of players who pushed Start, with P1 in bit 0. It separately describes game acceptance and credit deduction after return. Consequently the observed event supports a **source-semantic BIOS P1 Start indication with transfer**, not proof of game acceptance, consumed credit, arbitrary-BIOS causality, or physical-board behavior.

An arbitrary synthetic BIOS could assert the flag on a timer path and satisfy this predicate. That does not establish causality; the revised field `player_start_with_p1_indication`, adapter line, and current media documentation limit the claim to the indication actually observed. The timeout-only regression deliberately reads both input registers while ignoring their values, then reaches PLAYER_START without a qualifying BIOS flag; this must remain negative. The positive fixtures now branch on coin/Start values and publish the documented BIOS indication before transfer.

### Plan and source-gate reconciliation

Plan 05-14's truth and Task 1 require the source-qualified guest BIOS transfer after coin/Start. They do not require the game's post-return acceptance or credit deduction. Adding the semantic flag strengthens the prior host-ordering predicate. D-07 remains applicable: no host path fabricates a transfer or device response, and unsupported or contradicted source elements still halt acceptance. The source command adds S27 through S30c, including S29b, while retaining every formerly required row.

The Plan 05-14/05-15 interface edits carry the renamed field and generic log into the future smoke contract, preserving its pre-input negative control, observed/not_observed outcomes, fallback decision, selected-media prerequisites and other gates. They do not implement or execute Plan 05-15. T-05-52 remains open in the retained security register; this review does not close that threat, the plan, or the phase. Selected response remains unestablished, with no successful SUMMARY inferred from synthetic results.

### Consumers and boundaries

The native runner and Libretro adapter consume the strengthened public bit. The adapter emits its one fixed P1-indication line once per load. The local wrapper retains its allowlisted two-token `input_response` field, checkpoint validation, freshness rebuild and scripted-success condition; it does not derive a positive result from host edges or input reads. The public struct's prefix size/layout and version remain unchanged by the pre-release field rename. Unsupported input masks are rejected before mutation. Candidate/progress state remains per instance and is zeroed on reset/load.

Reviewed regression controls include polling-but-ignored timeout paths through native, qualifier and callback consumers; P2-only flags; positive and negative word lanes; a stale pre-input flag; flag clear; cartridge overwrite; host-write exclusion; a new Start epoch; invalid input masks; reset and instance isolation. The exact current-tree mutation and full verification receipts remain the owning debug run's responsibility.

### Evidence and limits

- Independently inspected the privately retained final `asan-final.log`: `mvs_import_contract`, `mvs_failure_diagnostics`, `mvs_callback_contract`, and `mvs_board_behavior` passed, 4/4, on the final source controls; aggregate test time 123.36 seconds and wall time 69.31 seconds. This supersedes the interim 111.87-second ASan/UBSan run inspected earlier.
- Independently inspected the privately retained final `debug-final.log`: 34/34 passed, wall time 147.05 seconds, including `qualification_runner` at 147.04 seconds. Its completed CTest `LastTest.log` records all 177 Python tests passing (`Ran 177 tests`, `OK`).
- Independently fetched the immutable S29/S29b source revision and traced write callbacks, observer state, public copy-out, native reporting, wrapper filtering and adapter logging.
- `git diff --check` produced no findings during final source review.
- The owning debug agent reported a manually removed flag-epoch conjunct killed by the timer regression, followed by restoration of the exact original bytes and a passing recheck. This is a manual C predicate mutation/revert check, not a Stryker run; Stryker is not configured. The retained debug record records both outcomes. Final source/rights/validation/public-content/G3 receipt coordination remains the owning debug run's responsibility and is not implied by this source-review verdict.
- No selected-media qualifier, private media inspection, frontend launch, hosted action or commit was performed by this reviewer. Pre-existing unrelated changes were excluded. Only this report was written.

_Reviewer: independent focused gsd-code-reviewer agent_
_Disposition: CR-01's host-ordering-only false-positive is repaired for the explicitly documented BIOS P1-indication contract; selected input acceptance remains unestablished._

### Final committed-source and evidence addendum

Independently inspected final amended source commit `fb5078a25b29b232aa619a3bcdeeb94ccd737e4b`: its parent is the recorded base and it contains exactly the 11 implementation/interface paths. Comparing those paths against the current worktree produces no delta. The only amendment after the full tests was the fixture reuse change independently reviewed below; runtime source stayed unchanged.

Independently computed SHA-256 from both `git show <source-commit>:<path>` and current file bytes. Both match the updated rights entries and both entries name that exact source commit:

| Test source | Verified SHA-256 |
|---|---|
| `tests/mvs/test_mvs.c` | `bcd57855c88587791a04682b948a1f201bec19b673b0da0a4fb126c1e5f16088` |
| `tests/mvs/test_mvs_qualification.py` | `e3d41b607f0cf574202f99d31b801e1d3640290580f5cc13f1e9bc9731eb0aa1` |

The rights delta changes only those two source identities; it retains MIT, affirmative rights, notices and provenance. The validation delta appends a dated repair receipt without replacing historical outcomes. It records the final synthetic test denominators consistently with the inspected logs, preserves the selected-run non-attempt and incomplete plan/phase/requirements, and retains the observation bound and unresolved cause statements. The debug record describes the same bounded contract and clearly distinguishes manual C mutation evidence from unavailable Stryker instrumentation.

No additional BLOCKER or WARNING found in these evidence deltas. Current docs/public-content/exact-G3 checks were still being coordinated by the owning run; this addendum does not assert their outcome or authorize selected execution. Only this review report was edited by the reviewer, and `git diff --check` remained clean.

### Fixture-only G3 repair re-review

The first exact G3 run rejected source commit `e0eb2bd` because the new timeout-fixture invocation repeated an existing media-member literal. Retain that failed result; it is not a successful gate receipt. A prior worktree public scan also stopped on the expected temporary stale rights identities. Neither failure is erased by this review.

The narrow follow-up in `tests/mvs/test_mvs_qualification.py` reads the already-generated synthetic BIOS ZIP, excludes `BIOS_MEMBER`, and passes the remaining `(name, payload)` tuples to the timeout fixture builder. The ZIP input is entirely generated by the test; extraction introduces no external-media trust boundary. Both imports already exist. Timeout bytecode, host schedule, negative assertion and runtime code are unchanged.

The reviewer independently loaded the fixture module, obtained the original positive fixture arguments from its AST, and compared the reused auxiliary tuples with the original arguments. They are equal. Rebuilding the old and new timeout fixtures and comparing the member names and expanded payloads of both archives also showed equality. No BLOCKER or WARNING found in this source delta. The owner reports the affected Debug retest passed 2/2, including importer positive 39/39 and mutation 23/23; final source amendment, rights rebinding and exact gate outcomes are pending.

At this intermediate checkpoint, source amendment and rights rebinding were pending; the previous Python rights hash was temporarily stale. That temporary state is superseded by the final identity check below, without erasing the failed gate result.

### Final amended identity check

The reviewer independently verified `fb5078a25b29b232aa619a3bcdeeb94ccd737e4b` has parent `e2c9d33b5f4ee7df652c6fac08d8219742006b08`, exactly 11 changed source/interface paths, and no remaining worktree delta on those paths. SHA-256 computed from both committed and worktree test bytes matches each rebound rights row; both `source_revision` values name the final amended source commit. The table above now contains these final identities. The failed intermediate commit is historical local provenance, not the current source identity.

No new findings. Exact current-revision docs/public-content/G3 outcomes remain the owning run's responsibility; source identity and rights verification alone do not claim those gates passed. Selected response remains unestablished, and no plan/phase completion is implied.

### Terminal documentation review

Reviewed the six terminal documents: the resolved debug archive, append-only knowledge-base entry, active STATE/ROADMAP, appended validation receipt, and this report. The archived session preserves the original failure, source-semantic limitations, manual C mutation/revert evidence, three debug cycles and concrete prevention controls. No source or scanner changed during this terminal review.

STATE and ROADMAP keep Plan 05-14 and Phase 05 incomplete, retain the selected GAME-02/MEDIA-03/04 prerequisites and open security statuses, and route the next user-invoked step to `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`. That is a continuation route after the debug boundary, not permission to auto-chain or treat the repaired observer as selected acceptance. C1..C47, total 50, MAX_RUN_CHUNKS 256, C50 R23 no-run and the unresolved original/C47 causes remain unchanged. The knowledge-base addition records the bounded fix and concrete recurrence tests without broad compatibility claims.

Current source is `fb5078a25b29b232aa619a3bcdeeb94ccd737e4b`; rights-only commit is `800e49f8385203a08fc56c09faa073c59314e6eb`. Source remains unchanged. The reviewer independently inspected the retained HEAD-scope public-content JSON: pass, zero findings, 3,817 history objects, 138 source files, and 50 passing rights rows. The owning run reports the exact G3 at that rights revision passed 214 segment-3 commits, 196 media digests, 49 media names and zero guest PCs with unchanged predicates. The reviewer reran `python3 tools/verify_playable.py --check-docs` during terminal review: exit 0, documentation gate passed.

These are receipts at the identified committed source/rights revision; they do not assert a future terminal-doc commit passed its post-commit scan. The exact immutable terminal-document provenance handling and final current-revision gates remain the owning run's responsibility. No additional BLOCKER or WARNING identified. Private temporary log roots were removed from this report; retained logs are identified by generic filenames only. Whole-file `scan_bytes` and `private_root_finding` checks of all six terminal documents returned zero findings/false during this review; `git diff --check` was clean.
