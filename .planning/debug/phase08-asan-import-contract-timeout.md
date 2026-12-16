---
status: verifying
trigger: "Phase 08 Plan 08-02: SDK ASan/UBSan mvs_import_contract CTest exceeds its existing 180-second timeout"
created: 2026-10-30
updated: 2026-10-30
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Current Focus

hypothesis: The positive suite still places the bounded real instruction-budget exhaustion workload under its cumulative 180s ceiling, leaving insufficient headroom after the first lifecycle extraction.
test: Both affected CTests passed serially under their unchanged180s limits. Static inventory and retained full logs confirm the unchanged118 combined invocations.
expecting: Executor can resume Plan08-02 source review and closeout from the uncommitted task2 work and retained passing/failing logs.
next_action: Parent executor reviews all remaining task2 changes, decides whether the installed debugger's literal additional revert/reconfirm campaign is needed, and performs required plan bookkeeping/commits. No summary, requirement completion, shipping, or phase transition was performed by this continuation.
bug_class: bohrbug
candidate_causes:
  - code: A specific import-contract test became pathological or hangs only under sanitizers.
  - configuration: The broad positive suite exceeds CTest's existing 180-second timeout due cumulative sanitizer overhead.
  - environment: Sanitizer runtime or host contention materially slows this test suite.
and_gate: Yes for the timeout: serial suite grouping and sanitizer overhead together exceed the aggregate bound. The stale missing-zoom negative is independent.
reasoning_checkpoint:
  hypothesis: The post-split positive CTest still groups real budget exhaustion with native input/media contracts beneath a cumulative 180s bound; the 36.6s bounded exhaustion case can push the serial total over the ceiling.
  confirming_evidence:
    - Current post-split focused timing completes renamed identity/real snapshot continuation in15.901s, held coin24.966s, held Start4.619s and budget exhaustion36.558s; all four pass naturally in82.044s.
    - The immediately preceding unchanged post-split CTest times out180.03s at the exhaustion boundary; its diagnostic neighbor passes75.37s, leaving room for the measured36.6s failure-diagnostic case.
    - A targeted process observation during held-coin execution shows active guest computation rather than waiting (16s CPU in16s elapsed).
  falsification_test: If either affected CTest still reaches180s, or the exact required regex loses an assertion, this partition is insufficient or invalid.
  fix_rationale: Reassign only the unchanged real budget-exhaustion diagnostic to the already-required failure-diagnostics suite; keep all assertions, native continuation, private metadata isolation and timeout values unchanged, and avoid adding load to the145s fuzz suite.
  blind_spots: Timing varies with host throughput. The completed focused run does not measure every current positive case; affected full CTest verification is required before acceptance. No native runtime defect has been demonstrated.
  candidate_causes:
    - config: Independent bounded real-work tests accumulate beneath one aggregate180s CTest timeout.
    - environment: Sanitizer overhead and host throughput consume the serial suite's available timing margin.
    - code: A pathological infinite loop is contradicted by natural completion of all timed expensive cases.
  and_gate: Yes: serial grouping plus sanitizer execution cost produces the timeout; changing test routing addresses the grouping while retaining sanitizer coverage.

## Symptoms

expected: The required ASan/UBSan verification set, including mvs_import_contract, completes within its registered 180-second CTest timeout.
actual: The pre-split direct sanitizer positive suite completed in 226.7s and exposed a stale zoom-fixture failure. After moving the lifecycle assertion and correcting that fixture, focused owned-debug cases pass and the fuzz/resource CTest passes in 145.20s, but mvs_import_contract still times out at 180s after 30 printed passing tests. Failure diagnostics passes in 75.37s.
errors: CTest reports timeout after 180 seconds. Its timeout helper also logs `sh: /bin/ps: Operation not permitted`; no Glueyneo child remained after either timed-out run. One unrelated gabbaboy CTest process was left untouched.
timeline: Diagnosed and attempted a non-relaxing test partition on 2026-10-30. The original direct run was bounded to 300s; the post-split required CTest set was serial. Timeout and acceptance set remain unchanged.
reproduction: `ctest --preset sdk-asan-ubsan -R '^(mvs_import_contract|mvs_failure_diagnostics|mvs_import_fuzz_corpus)$' --parallel 1 --output-on-failure --no-tests=error` from the checkout root. Post-split log: `build/phase08-02/asan-post-split/LastTest.log`; initial logs remain under `build/phase08-02/asan-first-run/` and `build/phase08-02/asan-serial-contract-after-dedup/`.

## Eliminated

- hypothesis: The isolated `test_frame_indexed_held_input` test itself hangs under ASan.
  evidence: The test was run by itself under the same ASan/UBSan build and succeeded in 6.4 seconds.
  timestamp: 2026-10-30
- hypothesis: Timed-out CTest invocations left a Glueyneo child process that slowed subsequent runs.
  evidence: Targeted process inspection found no Glueyneo child after timeouts; the only visible CTest belonged to unrelated gabbaboy work and was left untouched.
  timestamp: 2026-10-30

## Evidence

- timestamp: 2026-10-30
  checked: Complete bounded direct sanitizer positive suite with per-test timing, unchanged accepted source.
  found: All 103 tests finished in 226.7s (227.2s including importer setup). The renamed identity/continuation/lifecycle case took 74.0s; budget-exhaustion 40.0s; delayed coin polling 23.7s. One previously hidden failure occurred in `test_attract_checkpoint_without_frame_does_not_require_supported_zoom`: required/default zoom data now lets frame output succeed, while the historical negative expected `native_video_unavailable`.
  implication: The broad suite cannot fit the 180s bound on this run. Repartitioning the lifecycle block into the already-required fuzz/resource CTest retains all assertions under the unchanged bounds. The missing-zoom negative must exercise a legacy v2 normalized bundle without role 8; weakening the selected ZIP path is inappropriate.

- timestamp: 2026-10-30
  checked: Debug knowledge base, configured debugger skills, CTest registration, and positive suite dispatch.
  found: No matching prior timeout resolution or configured debugger skill. CTest runs the positive Python suite serially with TIMEOUT 180. There is no per-test coverage spectrum, so SBFL is unavailable. The same cutoff reproduced twice; no concurrency symptom is established.
  implication: Deterministic timing instrumentation is the next falsification experiment; no source behavior needs changing to measure it.

- timestamp: 2026-10-30
  checked: `ctest --preset sdk-asan-ubsan -R '^(mvs_import_contract|mvs_failure_diagnostics|mvs_import_fuzz_corpus)$' --output-on-failure --no-tests=error` and serial `mvs_import_contract` rerun.
  found: Failure-diagnostics and sanitizer fuzz CTest passed; contract CTest timed out at 180s twice. Both retained logs are in ignored `build/phase08-02/`.
  implication: Only the broad positive suite remains unresolved; sanitizer fuzz and failure-diagnostics are passing evidence.

- timestamp: 2026-10-30
  checked: Focused ASan execution of `test_frame_indexed_held_input` and targeted process inspection after timed-out runs.
  found: The named final test completes in 6.4s on its own, and no Glueyneo test child survived either CTest timeout.
  implication: Further timing must cover the earlier positive-suite cases to identify the cumulative cost or a different slow operation.

- timestamp: 2026-10-30
  checked: Bounded direct sanitizer positive-suite run with per-test monotonic timing (`build/phase08-02/debug-timing/asan-positive.log`) and targeted child process observation.
  found: First four cases take 6.9s. The renamed-media identity/continuation/lifecycle case completes successfully in 74.0s. During the lifecycle child, measured CPU 35.3s over 35s elapsed at 99.2% CPU and roughly 350MB RSS; it is actively computing rather than blocked. The suite passes its first 20 cases by cumulative 100.5s.
  implication: The combined real retry sweep and concurrency proof is a major serial budget contributor; the timing run continues to quantify remaining cost before any fix direction.

- timestamp: 2026-10-30
  checked: Unchanged renamed-media test under owned-debug, capped at90s, with per-child timings (`build/phase08-02/debug-timing/owned-debug-renamed.log`).
  found: It passes in26.552s. The argc6 `mvs_test --media-contract` lifecycle child takes20.553s; the argc4 normalized-bundle snapshot continuation child takes1.729s. The full same test takes74.022s under ASan/UBSan. Both diagnostic runs end naturally and leave no running child handle.
  implication: The lifecycle block is77% of its unchanged test's unsanitized runtime and the sanitizer run is2.8times slower overall. The independent block can be partitioned while preserving every assertion and the named required CTest regex.

- timestamp: 2026-10-30
  checked: Four focused owned-debug regressions after extracting the lifecycle call and deriving a legacy-v2 bundle without role8.
  found: Renamed normalization with native continuation, the separate allocation/retry plus four-thread lifecycle, required BIOS/SM1/zoom controls, and the corrected legacy-v2 no-frame test all pass (4 tests, 39.895s).
  implication: The focused assertions and fixture repair pass in owned-debug; sanitizer acceptance still requires the original CTest set.

- timestamp: 2026-10-30
  checked: Fresh serial required sanitizer CTest set after the partition (`build/phase08-02/asan-post-split/LastTest.log`).
  found: `mvs_import_contract` still timed out at180.03s after 30 printed tests through `test_missing_audio_region_is_a_safe_stop_without_guest_execution`; the corrected legacy-v2 test passed. `mvs_failure_diagnostics` passed in75.37s. `mvs_import_fuzz_corpus` passed in145.20s; all five Python tests passed in112.643s, including unchanged C allocation failure/retry and concurrent isolation assertions.
  implication: Moving lifecycle to the required fuzz/resource route preserved and passed its evidence, but did not resolve the broad positive timeout. A focused post-split timing diagnostic is required; do not claim sanitizer contract acceptance yet.

- timestamp: 2026-10-30
  checked: Fresh focused post-split sanitizer timing with per-child measurements, bounded to180s (`build/phase08-02/debug-timing/asan-post-split-focused.log`).
  found: All four cases pass naturally in82.044s. Renamed identity and real snapshot continuation15.901s (native continuation child4.599s), held coin24.966s (guest child22.853s), held Start4.619s (guest2.493s), real budget exhaustion36.558s (guest34.531s). Targeted process observation showed active guest computation at95.1%CPU during held coin, with16s CPU in16s elapsed. No source/runtime change was needed to complete these cases.
  implication: The first partition preserves its expensive lifecycle evidence but does not provide adequate positive-suite headroom. Budget exhaustion is independently bounded and belongs in existing failure diagnostics; moving only its suite entry keeps the original required CTest regex complete without new commands or more fuzz cost.

- timestamp: 2026-10-30
  checked: Static AST inventory after relocating the budget-exhaustion suite entry and `git diff --check`.
  found: Positive mode has102 cases, failure mode16; the budget case occurs exactly once in failure mode and is absent from positive. Native renamed packaging/snapshot continuation remains positive. The budget test body, every assertion, sanitizer setup, fuzz mode and all CTest timeouts are unchanged by this correction. Diff whitespace check passes.
  implication: Required routing retains the same118 combined positive/failure invocations; only one bounded diagnostic changes parent suite. Full affected CTests remain the acceptance check.

## Initial Diagnosis (pre-split; incomplete)

root_cause: Broad serial positive-suite grouping plus sanitizer overhead exceeds the unchanged180s aggregate timeout (measured226.7s). The renamed identity test includes a full allocation-failure/retry and four-thread normalization lifecycle child. Independently, the default required zoom role makes the old missing-zoom negative fixture valid for capture, so its old expected failure is stale.
fix: Not applied by this diagnostic worker; executor owns the source/test files and has the authorized partition and legacy-v2 fixture correction. Preserve `check_archive_call_lifecycle` assertions byte-for-byte. Move only its argc6 invocation to a separate Python test in the already-required fuzz/resource mode; keep argc4 actual snapshot continuation and native execution in positive.
verification: Complete direct sanitizer positive suite ran103tests in226.710s with one stale-fixture failure. Unchanged owned-debug renamed test passed in26.552s, including20.553s lifecycle and1.729s snapshot continuation. Existing CTest timeout logs remain in `build/phase08-02/asan-first-run/` and `build/phase08-02/asan-serial-contract-after-dedup/`; full diagnostic log is `build/phase08-02/debug-timing/asan-positive.log`.
files_changed: [".planning/debug/phase08-asan-import-contract-timeout.md", "build/phase08-02/debug-timing/time_positive.py"]
oracle_type: specified
guardrail_verdict: not_run_no_fix_applied

## Resolution

root_cause: The serial positive test grouping has insufficient timing headroom under sanitizer overhead. The first lifecycle extraction removes its largest cost but leaves a real256-chunk instruction-budget exhaustion diagnostic in the positive route; that independently bounded diagnostic takes36.558s on the current build. The preceding post-split positive route timed out180.03s. No native infinite loop, sanitizer finding, or instance-isolation defect was established.
fix: Move only the unchanged `test_budget_exhaustion_reports_a_sanitized_diagnosis_from_the_real_qualifier` suite entry from positive to existing failure mode. No assertion, guest instruction budget, private metadata boundary, CLI/CTest command, sanitizer configuration, or timeout is relaxed. The earlier lifecycle-to-fuzz and legacy-v2 fixture corrections remain intact.
files_changed_by_this_continuation: [tests/mvs/test_mvs_qualification.py, .planning/debug/phase08-asan-import-contract-timeout.md]
other_uncommitted_plan_work: [CMakeLists.txt, docs/mvs-media.md, src/host/mvs_archive.c, src/host/mvs_archive.h, tests/mvs/fuzz_import.c, tests/mvs/test_mvs.c]
oracle_type: specified
verification:
  target_test: {result: pass, test: mvs_import_contract, seconds: 137.47, unchanged_timeout_seconds: 180}
  mutation_check: {result: skipped, reason: No Stryker or mutation runner configured for this Python dispatch-only harness repair}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, evidence: One suite entry relocates; the entire test body and all assertions remain unchanged; combined invocation count remains118}
  adjacent_tests: {result: pass, suite: mvs_failure_diagnostics, seconds: 112.12, unchanged_timeout_seconds: 180}
  revert_and_reconfirm: {result: not_run, evidence: Preserved immediately preceding same-source post-split CTest timeout; no additional rollback campaign run yet}
  guardrail_verdict: pending

### Final continuation evidence and handoff

The affected verification command was:
`ctest --preset sdk-asan-ubsan -R '^(mvs_import_contract|mvs_failure_diagnostics)$' --parallel 1 --output-on-failure --no-tests=error`.
It exits0, reports100% passing, and runs the102 positive and16 diagnostic
cases in249.60s total:137.47s for import contract and112.12s for diagnostics.
Full logs are retained in `build/phase08-02/asan-balanced-contract/ctest.log`
and `build/phase08-02/asan-balanced-contract/LastTest.log`; the wrapper's
`exit-status` is0. These logs contain every passing case, including the real
cross-packaging snapshot continuation and the relocated256-chunk exhaustion.

The unchanged fuzz-mode implementation and C binaries retain the prior passing
145.20s evidence in `build/phase08-02/asan-post-split/LastTest.log`, including
the full allocation-failure/retry sweep and concurrent instance isolation.
This continuation did not rerun that unchanged workload. The original exact
three-name regex still selects every required assertion; no new CTest/mode was
introduced. No sanitizer finding is reported by either fresh affected suite.

The current report retains the original failed logs and distinguishes them
from the new passing evidence. No additional literal revert/reconfirm campaign
was run: the immediately preceding same-source pre-correction failure is
retained, but this is not represented as the installed debugger guardrail's
completed rollback signal. Accordingly no guardrail-accepted, archived or
resolved-session claim is made. Stryker is not configured. Independent review
of the complete task2 changes remains the executor's closeout responsibility.

All source work remains uncommitted at the parent's request. This continuation
changed only the one Python suite entry plus its explanatory comment and this
debug report. It did not edit the existing other task2 source changes or the
unrelated planning/config/preparation edits. No08-02 SUMMARY was created; all
Phase08 requirements and phase status remain unchanged. There is no required
user action for this internal handoff; the parent executor acts next.

## Specialist Review

The debugger returned the Python specialist hint. The configured skill roots contain no `python-expert-best-practices-code-review` skill, so no specialist skill was available. The manager independently checked that the proposed partition preserves the required named sanitizer route and keeps actual native execution and snapshot continuation in the positive route. The executor retains source ownership and will verify the unchanged timeout after applying the repair; no user confirmation is needed for this authorized test-harness correction.

## Required Coverage Mapping for Executor

- `test_selected_renamed_members_normalize_to_same_media_identity` invokes argc6 `mvs_test --media-contract` with baseline game/BIOS ZIPs and opaque reordered/deflated game/BIOS ZIPs plus private digest metadata. C dispatch is `tests/mvs/test_mvs.c:7033`; `check_archive_call_lifecycle` is at631–713; the allocation failure/retry sweep is662–680 and four-thread isolation683–705. The executor can extract this invocation without changing those C assertions.
- `mvs_import_fuzz_corpus` remains selected by the required sanitizer regex. Its existing mode first executes canonical and selected mutation corpora, then resource at/over controls, required main BIOS/SM1/zoom controls, matching-size/CRC wrong-SHA rejection, and both opaque archives requiring private hash metadata rather than marker-only acceptance. The extracted lifecycle method belongs in this same required route.
- The positive renamed method retains exact normalized bytes, two actual qualifier executions, and argc4 `mvs_test --media-contract` with two GNVM bundles, which observes actual snapshot restoration and continuation across packaging.
- The historical missing-zoom negative at `tests/mvs/test_mvs_qualification.py:6404` should explicitly derive a version2/count7 normalized legacy fixture from a validated full version3/count8 output, omitting only role8. Its no-frame-success and with-frame-refusal assertions can stay unchanged; the selected ZIP path continues to require every role.
