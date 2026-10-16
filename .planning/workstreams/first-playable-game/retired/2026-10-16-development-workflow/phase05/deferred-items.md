# Phase 05 deferred items

## Plan 05-18 (2026-10-12)

- `runtime_writable_storage` fails under `ctest --preset sdk-asan-ubsan`: the
  audit (`tests/tools/check_runtime_storage.py`) reports the AddressSanitizer
  instrumentation symbols (`____asan_globals_registered`, `l___unnamed_*`) as
  writable runtime storage. It passes in `sdk-debug` and is unrelated to the
  exception-clock change. Out of scope for 05-18; a later plan should either
  skip the audit for sanitizer builds or filter ASan symbols, with an
  explicit documented rationale.

## Plan 05-19 (2026-10-12)

- `runtime_writable_storage` still fails under the full `ctest --preset
  sdk-asan-ubsan` lane (51 of 52) for the same ASan instrumentation symbols as
  recorded under plan 05-18; unchanged and still out of scope. The plan's
  sanitizer evidence is owned-asan-ubsan (65 of 65) and the sdk-asan-ubsan
  `^mvs_` lane (9 of 9).


## Plan 05-12 (2026-10-12)

- `mvs_import_contract` and `mvs_import_mutation` fail under `ctest --preset
  sdk-tsan`: the test importer does not link because the prebuilt zlib archive
  lacks ThreadSanitizer instrumentation (`___tsan_func_entry` undefined). The
  same two tests fail identically at 18e78b2, before this gap round, so the
  failure predates 05-18..05-12 and is unrelated to REG_DIPSW. Out of scope; a
  later plan should build zlib with the sanitizer flags or exclude the importer
  from the TSan lane with a documented rationale.
- The pre-existing ASan `runtime_writable_storage` item above was likewise
  confirmed failing at 18e78b2.

## Plan 05-31 (2026-10-15)

- `python3 tools/owned_cpu/inventory.py self-test --build-dir
  build/owned-debug` exits 1 before the manifest refresh: its missing-field
  control removes the final `bus_cycles` inventory entry and correctly detects
  that absence, but the self-test hard-codes the former `reset_signal_events`
  message. `inventory.py` and `state-inventory.json` are unchanged and outside
  this plan's owned paths; Task 2 explicitly prohibits editing the generator or
  its rules. Preserve this as an unrelated current gate defect rather than
  waiving the control or altering CPU state evidence.
- Current owned Debug, owned ASan/UBSan, and SDK ASan/UBSan suites each stop at
  the pre-existing `planning_security_register_consistency` check: the
  unchanged `05-SECURITY.md` declares 28 open threats while 27 rows satisfy
  `block_on`. This register is outside Plan 05-31's owned paths. The mismatch
  also blocks completion of the owned and sanitizer gates, so no selected
  observation or C47 accounting was authorized.
