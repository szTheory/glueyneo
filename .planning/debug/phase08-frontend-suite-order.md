---
status: diagnosed
trigger: "G-08-1: Full frontend SDK suite passes CTest then fails interrupted install identity mismatch assertion; isolated controls pass."
created: 2026-10-31T18:00:00Z
updated: 2026-10-31T18:08:56Z
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: diagnosed
---

## Current Focus

confirmed_root_cause: CMake file(INSTALL) treats an equal-sized changed library as up-to-date when its source mtime falls in the same whole-second bucket as the installed destination. The test interrupts after this no-op and then expects the old matching runtime/info pair to mismatch.
bug_class: heisenbug-mandelbug (leading; host-time boundary suspected)
candidate_causes:
  - code: test assumes file(INSTALL) replaces a changed library before its barrier, without ensuring the installer's freshness predicate sees it as newer.
  - environment: filesystem timestamps have subsecond precision, while this CMake install path treats the equal-size artifact as up-to-date within one whole-second bucket.
and_gate: yes — changed library bytes alone are insufficient; same size plus the same whole-second mtime bucket makes CMake skip, and the barrier then runs before the info install, leaving a consistent old pair.
experiment_result: Same-second run reported `-- Up-to-date`, retained old runtime/info, and failed with `AssertionError not raised`; next-second control reported `-- Installing`, exposed new runtime with old info, and passed by raising the expected assertion.
missing_invariant: The test does not establish that the installed core was actually replaced with the new identity before assuming interruption created a mixed generation.
next_action: Return root-cause-only diagnosis with the controlled same-second failure, next-second control, affected test location, and missing invariant.

## Symptoms

expected: python3 tools/verify_sdk.py --suite frontend completes after CTest with current build-identity and workflow tests passing.
actual: Two sequential frontend runs passed CTest 15/15 then test_interrupted_install_refuses_mixed_identity failed because the expected installed-info/runtime identity mismatch did not raise. The isolated module passed 11/11; registered workflow controls passed 61 cases / 1243 assertions / zero skips.
errors: AssertionError from tests/workflow/test_build_identity.py::InterruptedBuildIdentityTests::test_interrupted_install_refuses_mixed_identity; preserved logs under build/phase08-13.
reproduction: Phase08 UAT Test25; code head 2a8d9b747b090bfea3001bae46031797eefd9dd6, summary-only HEAD b96c78d319f9c5c1db140ca55fc42c09c514e8bf.
started: Two sequential Plan08-13 frontend runs on 2026-10-31.

## Eliminated

- hypothesis: The runner's unittest assertion-count instrumentation suppresses or changes the expected mismatch assertion.
  evidence: The single-method run with identical wrappers passed when CMake installed the new runtime and captured the expected mismatch; the same wrappers failed only when the artifact mtime was moved into the same-second bucket, and the next-second control passed.
  timestamp: 2026-10-31T18:08:00Z

## Evidence

- timestamp: 2026-10-31T18:00:00Z
  checked: Phase08 UAT and active workstream state
  found: G-08-1 preserves full-suite failures separately from passing isolated interrupted-build tests; no full-suite rerun is required for this diagnosis.
  implication: Investigate workflow context using reduced tests; preserve original evidence and all source files.
- timestamp: 2026-10-31T18:03:00Z
  checked: build/phase08-13/build-identity-workflow-repeat.log; tests/workflow/test_build_identity.py; CMakeLists.txt
  found: The preserved isolated-module run reports all 11 tests passing, including the interrupted-install test. That test builds and installs an old generation, rebuilds a newer generation, inserts its barrier immediately after the generated `file(INSTALL ... TYPE SHARED_LIBRARY ...)` line, kills the install process at the barrier, and expects installed runtime/info mismatch while the old info remains. The source has no added logging to identify which identity was installed.
  implication: The earlier file-freshness hypothesis is not yet supported by direct observation. The registered isolated path is red-capable but its successful preserved run does not explain the context-sensitive failure; inspect the suite runner and failed-run evidence before another execution.
- timestamp: 2026-10-31T18:04:00Z
  checked: build/phase08-13/frontend-suite.log; build/phase08-13/frontend-suite-final.log; tools/verify_sdk.py
  found: Both preserved full-suite logs contain only the top-level `frontend workflow control failed: test_build_identity.py` receipt, not the unittest traceback or installed identities. The registered-control runner injects a temporary child-only `sitecustomize` to wrap unittest assertions for counting, then runs normal unittest discovery; the method's own build and install occur in fresh TemporaryDirectory trees.
  implication: Full-suite failure cannot be attributed to CTest directly through shared build files, and preserved logs do not distinguish assertion-wrapper effects from host timestamp/load sensitivity. The next run isolates the one method and records the actual post-barrier runtime, info, hashes, mtimes, and install output while preserving the runner's wrapper behavior.
- timestamp: 2026-10-31T18:06:00Z
  checked: One invocation of only test_interrupted_install_refuses_mixed_identity with filtered suite environment, identical assertion-count wrappers, and in-memory artifact snapshots
  found: The normal single-method path passed. The second build produced a same-size dylib with a different hash and 0.1.1 runtime; after interruption CMake reported Installing, installed hash/runtime changed to 0.1.1, old info remained 0.1.0, and the helper raised the expected mismatch assertion. Its subsequent clean retry reported the library Up-to-date.
  implication: Assertion counting does not by itself cause the failure, and freshness skip was not observed under ordinary timing. The recorded timestamps put the new library about 2.5 seconds after the old installed artifact, so test the same-second boundary directly before ruling out the prior leading hypothesis.
- timestamp: 2026-10-31T18:07:00Z
  checked: One invocation of only test_interrupted_install_refuses_mixed_identity with suite assertion wrappers and an in-memory same-second mtime condition
  found: The old installed library and new build library were both 643,880 bytes with different SHA-256 hashes. The new source mtime was 500 ms after the installed file while both fell in the same whole-second bucket. CMake printed `-- Up-to-date` for the library; after the barrier/kill the installed runtime and info both remained generation 0.1.0, so the test failed exactly with `AssertionError not raised`.
  implication: The previous leading hypothesis is supported: the timestamp/size freshness rule can suppress the library replacement and preserve the old matching pair. The suite counter wrapper is not sufficient to cause this: the same wrappers passed when the source mtime was several seconds newer. Run a next-second control changing only the timestamp bucket.
- timestamp: 2026-10-31T18:08:00Z
  checked: One-method positive control with source mtime set to 1.5 seconds into the next whole-second bucket, leaving the rebuilt library bytes and filtered environment unchanged
  found: CMake printed `-- Installing` for the changed library; after the barrier the installed runtime was 0.1.1 while installed info remained 0.1.0, and the one-test suite passed because the expected mismatch assertion fired.
  implication: Changing only the timestamp bucket from same-second to next-second changes the install from skipped to copied. This completes the causal comparison and supports the prior leading hypothesis.

## Resolution

root_cause: The interrupted-install test's fixture can produce a new Libretro library with the same byte size as the installed old library and a source mtime in the same whole-second bucket. CMake file(INSTALL) then reports the library Up-to-date despite different bytes. The barrier is placed after that no-op, before the info install, so the installed runtime and info both remain old and the expected mismatch assertion does not raise. The triggering environment condition is timestamp-bucket alignment; the code defect is assuming changed bytes guarantee a copy.
fix: No fix applied; root-cause-only diagnosis. Missing invariant: before interrupting, ensure the install step actually replaced the runtime with the new identity (or ensure its mtime is newer at CMake's comparison granularity); assert the observed install action/identity rather than assuming a copy.
verification: Reproduced exact AssertionError-not-raised failure with the same-second condition under the suite's assertion wrappers. With only the mtime moved into the next second, CMake installed the same changed library and the test observed the expected mismatch. Preserved full-suite failure logs do not include original mtimes, so the historical runs' exact timestamps cannot be confirmed from those logs.
files_changed: []
