---
status: investigating
trigger: "Git archive completeness blocks Phase 05 recovery"
created: 2026-10-14T02:18:25Z
updated: 2026-10-14T02:55:19Z
---

## Current Focus

hypothesis: UNKNOWN; a transient difference occurred at the original archive boundary, but current probes do not reproduce it.
test: Diagnostic controls and final current-source owned-debug/content gates completed; no original or recurring mismatch was captured.
expecting: Only a retained mismatch can identify differing relative paths/types and distinguish archive transformation from acquisition or comparison state.
next_action: At the next separately authorized 05-27 Task 1 required machine gate, enable existing private capture for directly invoked CTest. If archive rejection recurs, stop and compare its immutable commit/archive SHA-256 and differing paths/types with the pinned tree and attributes/configuration before any causal repair. A spontaneous capture is not a prerequisite to that scheduled gate; no broad causal reruns are authorized here.
reasoning_checkpoint:
  hypothesis: The existing incomplete-archive exception loses the differing path/type information because it emits only a constant string.
  confirming_evidence:
    - The original retained outcome names only the constant error and has no raw map.
    - New synthetic tar regressions are RED: count assertion fails and bounded metadata is absent (2 tests; 1 failure and 4 subtest errors).
  falsification_test: A real mismatching tar with missing, extra and changed-mode entries exposes counts and bounded private examples before any code change.
  fix_rationale: Retain bounded structured mismatch examples on the exception for private diagnosis, expose only counts in its message, and leave comparison/rejection unchanged; this repairs observability only.
  blind_spots: The original production mismatch and historical25 cause are still unobserved; telemetry cannot establish or repair either cause.
  candidate_causes:
    - code: constant exception discards mismatch information (confirmed telemetry limitation).
    - environment: original failed command output was not durably retained (reported by manager).
  and_gate: No for the telemetry limitation itself; no causal collapse is made for the original failure.
bug_class: heisenbug-mandelbug; original failure has not reproduced in standalone or suite GuideClaim execution.
candidate_causes: code/test patch contamination; config/local archive attributes or tar mode transformation; data/committed export attributes.
and_gate: Unknown until the exact path/type mismatch is measured.
known_pattern_candidate: snapshot-inventory-mismatch is distinct and must not be assumed from shared snapshot code.

## Symptoms

expected: Required owned Debug qualification_runner tests accept a complete committed-source archive, reach their intended assertions, and pass before the C27 recovery observation.
actual: Plan 05-27 halted before C27 because owned Debug passed 64/65 and qualification_runner failed before the guide status-claim assertion. C26 and the shared rerun table remain unchanged.
errors: GuideClaimTest.test_claims_appended_after_the_generated_block_are_rejected expected a status-claim rejection but received "Git archive does not contain the complete committed source tree" from _archive_members.
reproduction: ctest --preset owned-debug --output-on-failure --no-tests=error, as recorded at the 05-27 precondition revision 567a732. The relevant Python suite is tests/tools/test_verify_playable.py; use targeted diagnostics to identify the mismatch before repeating a broad suite.
started: The 05-27 required gate failed after 05-29 repair completion. Owned Debug had passed 65/65 at af5aacf. A distinct historical 25-SR-06 failure in ConsumerInputTest.test_tracked_receipt_must_match_its_committed_inventory remains UNKNOWN after one passing 05-29 diagnostic; shared archive code does not establish a shared cause.

## Eliminated

- hypothesis: The current pinned frontend source deterministically differs from its Git archive or always fails the GuideClaim assertion.
  evidence: Exact GuideClaim test passed all five claims with 618 expected and archived paths and zero differences; a complete test sequence also passed that case.
  timestamp: 2026-10-14T02:29:05Z
- hypothesis: The earlier snapshot-inventory-mismatch pattern identifies this failure's raise origin.
  evidence: The current reported exception originates at _archive_members before materialization; the known pattern occurs after materialization or during verify_snapshot.
  timestamp: 2026-10-14T02:29:05Z

## Evidence

- timestamp: 2026-10-14T02:47:43Z
  checked: Corrected diagnostic source commit, rights rebinding, final required owned-debug and current-branch content gates.
  found: Diagnostic implementation is committed at 63c1d2c217887c35de68f847ed0db59de6c6250e. Final owned-debug passed 65/65 in 127.79s, including qualification_runner and its 177 Python tests (118.697s). Direct private capture was enabled; zero recurring mismatch reports were produced. Current-source/HEAD-history scanner passed with zero findings and 46 rights items; inventory SHA-256 f67162989c159323373f2f4b4eaf8f057ea02796c931217baea160503e3bf33f. Whitespace checks passed and all three unrelated hashes remain unchanged/unstaged.
  implication: Diagnostic-only controls are verified; original and historical25 causes remain independently UNKNOWN. This fresh pass cannot replace the preserved failed outcomes or authorize original-cause closure, C27, or phase acceptance.
- timestamp: 2026-10-14T02:47:43Z
  checked: Content-gate correction and superseded test invocation.
  found: The first post-implementation default all-ref scanner reported one newly introduced synthetic absolute-path canary and inherited all-ref history findings. Replacing that canary with a generic absolute path preserved its unsafe-path contract (fresh SnapshotTest30/30 in3.687s). Only the latest own private implementation commit was amended; no other refs/history/dispositions/scanner rules changed. The earlier direct qualification_runner passed1/1 at superseded source before the correction, and had finished before source changed; it was not interrupted. Final verification uses corrected source above. The current-branch HEAD history scope matches the existing Phase05 public-content receipt.
  implication: Failed content output and earlier gate are retained point-in-time evidence; no default all-ref success is claimed and no inherited history finding is silently cleared.

- timestamp: 2026-10-14T02:38:19Z
  checked: Independent review of sink propagation and final targeted privacy controls.
  found: Review warned that passing the private sink setting to all Runner children could disclose its value in child output. New real-child regression was RED1/1 before clean_environment blocked that setting; latest SnapshotTest GREEN30/30 in 4.134s. Direct caller-environment Python capture still works; Git/build/frontend/Runner children receive no sink setting. Documentation narrows capture to directly shell-invoked Python/unittest/CTest. No absolute sink is emitted, and unrelated hashes remain identical.
  implication: This supersedes the prior broad propagation behavior recorded at 02:34:42Z. Default and public child-output boundaries are protected without broad redaction changes. Original root cause remains UNKNOWN.

- timestamp: 2026-10-14T02:34:42Z
  checked: Latest source/test diagnostic capture controls before independent re-review.
  found: SnapshotTest 29/29 in 4.035s; real child invocation with clean_environment preserves the opt-in setting, returns the original rejection, writes JSON privately, and prints no diagnostic directory. Captured reports bind immutable commit and archive SHA-256. Directory/file replacement is now a reported type difference. All three unrelated hashes remain unchanged; git diff --check passes.
  implication: Telemetry is usable at the production failure boundary; it does not identify the original cause. Await independent review, manager implementation commit, strict rights refresh, then one current required Debug gate. No selected qualification or counter change occurred.

- timestamp: 2026-10-14T02:32:33Z
  checked: Review feedback and real temporary Git control at the production create_snapshot boundary.
  found: Setting only temporary .git/info/attributes to ignore writer.c produces a concrete expected file/archive absent mismatch. This is a control, not the original cause: the current project has no such attribute file. Independent review required normal invocation opt-in capture and directory replacement diagnosis. New regressions were RED (3 tests, 5 failures) before those changes.
  implication: Opt-in capture now belongs at the real production rejection and preserves its token; no attribution to the original failure is made.

- timestamp: 2026-10-14T02:29:05Z
  checked: Agent-authored diagnostic regressions before and after bounded telemetry source change.
  found: Actual RED was 2 tests with 1 assertion failure and 4 subtest errors; counts and archive_mismatch metadata did not exist. After change, SnapshotTest passed 26/26 in 3.401s, including missing/extra/mode mismatch, sample counts 1/5/6, 300-character path truncation, empty matching maps and unsafe-path privacy controls. git diff --check passed.
  implication: Observability contract is exercised without suppressing the archive boundary. This is not a reproduction or repair of the original unexplained failure. Python specialist skill was unavailable in the listed skills; independent typed review is pending through manager.

- timestamp: 2026-10-14T02:29:05Z
  checked: One instrumented complete tests/tools/test_verify_playable.py sequence using unchanged production functions, including all archive member comparisons.
  found: Ran 170 tests in 120.081s, OK; no differing expected/archive map was observed. The wrapper recorded actual maps and delegated unchanged to the original parser; it did not mock away the boundary.
  implication: No stable order-dependent contamination was observed in this sequence; intermittent contamination remains unproven. This pass does not clear the original owned-debug failure.
- timestamp: 2026-10-14T02:29:05Z
  checked: Fixed 100-archive sample using production _git_archive at the immutable frontend receipt revision, independent of test fixture mutation.
  found: 100 comparisons each showed 618 expected/618 archive paths with no type differences; no failed tar was produced to retain.
  implication: Production archive drift was not observed under these standalone conditions. This sampling cannot exclude a transient condition present only during the original CTest invocation.
- timestamp: 2026-10-14T02:29:05Z
  checked: Three unrelated files against entry SHA-256 baseline and original failure log availability.
  found: All three unrelated file hashes remain identical. Manager reports no retained original 05-27 raw output path; historical25 logs exist separately and were not overwritten.
  implication: Original mismatching map cannot be reconstructed from retained raw evidence; historical25 cause remains independently UNKNOWN.

- timestamp: 2026-10-14T02:25:00Z
  checked: Private wrapper around the unchanged _archive_members and exact GuideClaim test, at entry HEAD.
  found: All five claim subtests saw 618 expected and 618 archived paths with zero type differences; test passed once. No local info/attributes file or archive-related local configuration was found. Git is 2.41.0.
  implication: A passing retry does not clear the failure; test order/timing or transient archive state remains a candidate. No per-test coverage is available, so SBFL is skipped.

- timestamp: 2026-10-14T02:18:25Z
  checked: Current STATE, 05-27-SUMMARY and execution-closeout review at entry a9e5a1976eaa2295bbdb4286077c42d7cc82d559.
  found: No source/test changes occurred after af5aacf136237c989ba585e6b7366fe3deef23c5; the current failed gate stopped before any C27 production qualification. Existing closeout reports preserve both archive failures as distinct UNKNOWN outcomes.
  implication: Investigate the archive/test boundary without guest runs, counter changes, exclusions, baseline updates or acceptance claims.

## Resolution

<!-- Original failure unresolved; diagnostic-only implementation is verified. -->

root_cause: UNKNOWN; no concrete original path/type mismatch or causal production mechanism has been reproduced.
fix: Diagnostic-only public counts and bounded private metadata; opt-in out-of-tree atomic mode-0600 JSON capture binds immutable commit/archive digest; expected-file/directory collision is diagnosed; private sink setting is removed from build/Git/frontend children. Original cause remains UNKNOWN.
oracle_type: specified; counts/types/bounds/privacy are explicit diagnostic contracts, not a crash oracle or proof of original cause.
verification: Diagnostic only: standalone GuideClaim five claims matched 618 paths/types; instrumented unchanged Python suite 170/170; fixed archive sample 100/100 matched. Telemetry/capture/privacy RED then targeted GREEN 30/30. Final corrected owned-debug 65/65 includes qualification_runner's 177 Python tests; direct opt-in captured zero recurring mismatches. Current-source/HEAD-history content scanner passed, findings 0, rights 46. Original-cause guardrail cannot pass because the original mismatch has not reproduced; no causal fix is accepted. Stryker not configured (mutation check skipped); no rejection or existing assertion removed. Independent typed review accepted final diagnostic controls. All three unrelated files byte-identical and unstaged.
files_changed: [tools/verify_playable.py, tests/tools/test_verify_playable.py, docs/testing.md, docs/rights-inventory.md]
implementation_commit: 63c1d2c217887c35de68f847ed0db59de6c6250e
disposition: No-progress guard stop after two consecutive auto-resumes with unchanged next_action; investigating, not resolved, abandoned or awaiting_human_verify. No archive_session or knowledge-base resolution entry is appropriate. Parent saves this honest blocked checkpoint; Phase 05/05-27 remain incomplete.

## Workflow stop

Auto-resume 1 performed a bounded read-only check of available project/temporary evidence and found no naturally failing archive capture. Auto-resume 2 reconciled the unchanged missing evidence through a read-only debugger handoff. Neither performed tests, probes, sampling, edits or commits; both returned CONTINUE_REQUIRED with the exact recorded next_action unchanged. The installed debug workflow's two-unchanged-resume guard therefore stops this invocation. Missing evidence is the actual failing archive's immutable identity and path/type delta; another passing rerun cannot supply it.


## Dated routing addendum — 2026-10-14

The distinct archive-recovery-deadlock session supersedes the circular capture-before-producing-run disposition above. One deliberate readiness gate at330f88d passed65/65 and177/177, both original cases, no skips and zero captures; it resolves no historical cause. Plan27 is reopened incomplete with a byte-identical historical halt and fresh Pattern C required-gate handoff. Capture is scheduled at its next directly invoked required CTest, before C27; stop on actual failure. This original archive investigation remains investigating, root cause UNKNOWN, with all failed historical outcomes retained. No causal fix or archive resolution is claimed.
