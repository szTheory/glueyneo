---
status: resolved
trigger: "G3 private-root blocks Phase 05 recovery"
created: 2026-10-14
updated: 2026-10-14
---

## Current Focus

hypothesis: G3's diagnostic-text redactor treats a generic temporary-file suffix in historical Python source as a private root.
test: Attribute the recorded finding to its exact immutable source bytes, then test a narrowly bound source disposition and malicious controls through the full G3.
expecting: Only the proven generic suffix is dispositioned; real paths, identities, media values, binaries and unauthorized changes still fail.
next_action: Pause at the debug boundary; next authorized command is $gsd-execute-phase 05 --gaps-only --ws first-playable-game, fresh Pattern C at every Task 1 gate before C27.
bug_class: bohrbug
reasoning_checkpoint:
  hypothesis: G3 treats the quoted generic temporary suffix as a private root because diagnostic punctuation canonicalization conflates the suffix with a path start.
  confirming_evidence:
    - The attributed exact line has a generic-root hit and no specific-root hit.
    - The bare-username predicate is false; the complete added-text digest is pinned to the immutable object.
  falsification_test: Replacing only that quoted suffix in the exact historical added text would leave the private-root finding if another root caused it.
  fix_rationale: Bind a source-only disposition to the full commit, exact path and complete added-text digest; re-scan remaining text and retain username scanning on original text. Other G3 predicates consume original bytes.
  blind_spots: Independent focused review accepted with zero findings; immutable source/doc ownership qualification is required in all three gate copies. Current report has no guest PCs; a synthetic guest-PC control exercises that predicate.
  candidate_causes:
    - code: unstructured diagnostic root detection overmatches a source suffix
    - data: a genuine private path in the historical addition
    - environment: a runtime-specific root or account caused the match
  and_gate: no; generic source canonicalization alone reproduces the finding, while specific-root and username predicates are false

## Symptoms

expected: Plan 05-27 Task 1 G3 accepts public-safe reviewed diagnostic source and continues to the remaining required gates before C27.
actual: Full G3 exits 1 before native/build/CTest/qualification gates with one private-root finding in diagnostic commit 63c1d2c217887c35de68f847ed0db59de6c6250e, tools/verify_playable.py.
errors: One content gate finding; no provenance or ownership findings. Raw output and source attribution are retained outside Git.
timeline: Recorded at execution revision 19659ed608d5be3b704ea17074708a36a5edacaf; blocked closeout ef7f7959f1f8e5ae454d4f1e48b4da822e605cb0 preserves 0/3 and C26.
reproduction: Run the full Task 1 G3 from 05-27-PLAN.md with local private inputs; its historical scan includes the immutable diagnostic commit.

## Evidence

- timestamp: 2026-10-14
  checked: Existing full G3 capture and read-only attribution from the prior execute step.
  found: 70 segment-3 commits scanned; one finding. Specific runtime-root and bare-username predicates were false; generic-root predicate was true on a temporary-name suffix.
  implication: A source-text classification defect is a concrete candidate; both original archive-completeness causes remain independently UNKNOWN.

- timestamp: 2026-10-14
  checked: Original full G3 from the current 05-27 plan, executed with actual local private archives.
  found: Exit 1 with exactly one content finding; immutable added-text SHA-256 is 10bbfdf0ccf9b372534ee3e0709f0720abb17f7762e0689170c1a0a465959911. The exact attributed temporary suffix has no username hit.
  implication: Deterministic source classification is confirmed; SBFL is skipped because no per-test coverage is configured, and bisect is unnecessary after exact immutable source attribution.

- timestamp: 2026-10-14
  checked: Corrected exact embedded full G3 with actual local private archives, captured outside Git.
  found: Exit 0, zero findings, 71 segment-3 commits, 120 media digests, 30 media names, zero guest PCs, and empty stderr.
  implication: The narrow source correction clears the recorded G3 blocker; no build, qualifier, counted private scenario or archive diagnostic was rerun.

- timestamp: 2026-10-14
  checked: Agent-authored specified-oracle source and embedded-gate regressions plus adjacent suites.
  found: Nine G3 regressions, 32 unchanged private-path tests and 19 public-content tests pass. Unknown full/short commit IDs, different paths, neighboring byte changes and duplicate source lines fail closed. Encoded paths, local identity, all original predicates, binary content and undeclared ownership controls remain enforced.
  implication: No blanket source or rule exemption was introduced; all three inline gates use identical corrections.

- timestamp: 2026-10-14
  checked: Runtime restoration of the original predicate and targeted manual mutations.
  found: The original predicate produces five regression failures. Removing commit, path, added-byte or identity bindings is rejected by the authored suite, with zero test errors.
  implication: The correction causes the pass and the regression oracle protects the scope boundaries. Stryker is not configured; manual fault injections supplement the explicitly skipped Stryker signal.

## Eliminated

- hypothesis: The attributed suffix contains a genuine runtime-specific root or bare local identity.
  evidence: Recorded specific-root predicate and direct username predicate are both false.
  timestamp: 2026-10-14

## Resolution

root_cause: G3 applies unstructured diagnostic punctuation canonicalization to historical Python source, so the reviewed quoted generic temporary suffix is classified as a private-root path.
fix: Added a source-only predicate with exact full commit, path and complete added-text SHA-256 binding; only the exact suffix is substituted for the root scan. Original text remains the identity and all-other-rule input. Updated all three inline G3 copies consistently.
oracle_type: specified
verification:
  target_test: { result: pass, tests: 9 }
  mutation_check: { result: skipped, reason_if_skipped: Stryker is not configured; four manual scope/identity fault injections were rejected }
  no_op_deletion: { result: pass, deletion_justified_by_rca: true, rationale: Only the exact proven false-positive suffix is substituted; all remaining source and other original gates are scanned }
  adjacent_tests: { result: pass, suites_run: [private_paths_32, public_content_19] }
  revert_and_reconfirm: { result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, evidence: Original full G3 exits 1 with one finding; corrected full G3 exits 0 with zero findings; restoring original predicate fails five authored regressions }
  full_g3: { result: pass, commits: 71, media_digests: 120, media_names: 30, guest_pcs: 0, findings: 0, stderr_bytes: 0 }
  guardrail_verdict: accepted
files_changed: [tools/g3_source.py, tests/tools/test_g3_source.py, docs/testing.md, .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-PLAN.md]

## Scope and authorization

The user invoked find-and-fix debug for this concrete recorded blocker after the preceding execute stop. Symptoms are already established in the canonical 05-27 summary and retained capture; do not re-ask their five fields or require a spontaneous future failure. Routine repository correction, regressions, independent focused review and commits are authorized in this debug step. Pause before execute, plan, whole-phase verify, shipping or any other named workflow step.

Preserve the historical halt and 05-25/26 records, exact shared rerun table, C26, MAX_RUN_CHUNKS256, budgets/goldens, original archive rejection and private-sink redaction contract. Do not run C27, rewrite Git history, waive a file/commit or report original archive causes resolved. G3 corrections must retain all original gates and qualify any separately reviewed debug source commits by immutable object and exact changed paths. The three unrelated baseline changes are outside this session.

## Independent focused review

After the source commit was qualified by exact SHA/path set, the exact corrected full G3 passed at source revision `409be14c50ac92195fca70b3cb4576b9eedc2fe7`: 72 segment-3 commits, 120 digests, 30 names, zero guest-PC candidates, zero findings, exit 0 and empty stderr. Nine G3 regressions also passed. Final documentation/PLAN integration retains these same guards and requires a fresh final history check before terminal closeout.

Native-resolved gsd-code-reviewer accepted with zero findings. The reviewer independently ran nine source-disposition tests and 51 adjacent tests, confirmed all three embedded gates identical, and confirmed original privacy/content/binary/ownership/provenance checks remain intact. The requested Python specialist skill was unavailable in the installed skill catalog; this independent focused review supplies the technical review.

## Integration and recovery boundary

Source correction: `409be14c50ac92195fca70b3cb4576b9eedc2fe7`, exactly tools/g3_source.py, tests/tools/test_g3_source.py and docs/testing.md. The rights inventory binds the original new test to that immutable source revision. Debug source and documentation commits are separately qualified by full SHA and exact changed-path sets in all three G3 copies, with original single-parent/no-deletion guards. No runtime ownership set is widened.

The original 05-27 canonical SUMMARY remains blocked 0/3 and records its actual failed G3 result. Current STATE/ROADMAP/RESUME route the next authorized command to `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`, fresh Pattern C at every Task 1 gate before C27. No owned Debug/SDK gate, C27 or other counted private scenario ran here. Phase 05 is incomplete; both historical archive causes remain independently UNKNOWN. Six protected baseline hashes and the exact shared table were preserved.

## Blameless postmortem

Post-inventory integration caught the existing public-content test's exact 46-item cardinality assertion: the new original test makes 47 items. The narrow assertion update and explicit admission documentation received independent review with zero findings; no byte, path, notice, provenance or rights check changed. The complete affected suite then passed 60/60 (nine G3, 32 private-path, 19 public-content tests). Existing workflow tests are explicitly excluded from inventory candidates, so this assertion-only workflow test requires no new rights row.

Why not caught: the original gate applied a diagnostic punctuation heuristic directly to source, with no source-disposition regression oracle.
Recurrence guard: tests/tools/test_g3_source.py specifies the exact historical-object disposition and fail-closed mutations, original-rule controls and equality of all three PLAN copies. The global private-sink redactor remains unchanged. Synthetic tests and full private-input G3 provide different evidence: the current report has zero guest-PC candidates, so only the synthetic control covers that rule in this debug run. Stryker was unavailable; explicit manual faults are supplemental evidence, not a Stryker pass.
