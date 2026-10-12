# Phase 05 deferred items

## Plan 05-18 (2026-10-12)

- `runtime_writable_storage` fails under `ctest --preset sdk-asan-ubsan`: the
  audit (`tests/tools/check_runtime_storage.py`) reports the AddressSanitizer
  instrumentation symbols (`____asan_globals_registered`, `l___unnamed_*`) as
  writable runtime storage. It passes in `sdk-debug` and is unrelated to the
  exception-clock change. Out of scope for 05-18; a later plan should either
  skip the audit for sanitizer builds or filter ASan symbols, with an
  explicit documented rationale.
