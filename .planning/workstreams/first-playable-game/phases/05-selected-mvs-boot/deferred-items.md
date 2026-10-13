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
