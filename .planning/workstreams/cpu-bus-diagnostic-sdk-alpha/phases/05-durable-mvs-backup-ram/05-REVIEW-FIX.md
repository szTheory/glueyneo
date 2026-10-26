---
phase: 05-durable-mvs-backup-ram
fixed_at: 2026-10-26T22:44:57Z
review_path: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-REVIEW.md
iteration: 2
findings_in_scope: 2
fixed: 2
skipped: 0
status: all_fixed
---

# Phase 05: Code Review Fix Report

**Updated at:** 2026-10-26T22:44:57Z  
**Source review:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-REVIEW.md`  
**Iteration:** 2

This report records both review iterations. The original four findings were fixed in iteration 1; that review is preserved at `history/05-REVIEW-initial.md`. This iteration fixes the two warnings in the current review. The iteration 1 fixes were validated at `82fd428bd812b7914ff9830c66222e3a1c5b9567`; the follow-up fixes are at `f1de5bc37c3735b7996cb269a8ce9e8358f93469`. Frontmatter counts describe the current two-finding review.

## Original Review Issues (Iteration 1)

### CR-01: POSIX-only save harness breaks the Windows build

**Files modified:** `tests/sdk/save_process.c`, `CMakeLists.txt`, `docs/native-save.md`, `experiments/owned_cpu/source-manifest.json`  
**Commit:** `5afb0ed5`  
**Applied fix:** Non-Darwin builds compile a portable unsupported stub; CTest marks the process test skipped with return code 77 outside Darwin. Refreshed the owned CPU source manifest for the CMake change. Documentation states the host limitation.

**Verification:** `clang -std=c17 -Wall -Wextra -Wpedantic -Werror -D_WIN32 -U__APPLE__ -fsyntax-only tests/sdk/save_process.c` passed; `python3 tools/owned_cpu/inventory.py check` passed; `cmake --preset sdk-debug` passed. The `_WIN32` syntax check used Clang and is not an MSVC build; Windows/MSVC remains unverified.

### CR-02: A missing first save aborts reader startup

**Files modified:** `tests/sdk/save_process.c`, `tests/sdk/test_save_process.py`, `docs/native-save.md`  
**Commit:** `a54ae11d`  
**Applied fix:** The host distinguishes an absent first slot from a valid save and invalid/unreadable existing data. An absent slot starts with zero SRAM and unknown baseline without importing; existing malformed or unreadable data still fails closed. Added a first-slot startup regression and documented the outcomes.

**Review disposition:** Automated process/docs regressions pass; the independent re-review found no additional human verification necessary.  
**Verification:** `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` passed 1/1. The final process/docs command below passed the first-slot regression and documentation checks.

### CR-03: Uncertain commit drops the only pending transfer

**Files modified:** `tests/sdk/save_process.c`, `tests/sdk/test_save_process.py`, `docs/native-save.md`  
**Commit:** `4a4848c1`  
**Applied fix:** The host retains the slot, immutable export bytes, receipt, and owner while the transaction is uncertain. It gates further guest/lifecycle work until an explicit retry or deliberate discard. Retry repeats durable sync/close and ACKs the retained receipt without readback. Added forced post-rename uncertainty tests for retry and discard. Process-interruption recovery remains outside this 05-01 host-process repair and is documented for later planned work.

**Review disposition:** Automated process/docs regressions pass; the independent re-review found no additional human verification necessary.  
**Verification:** `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` passed 1/1. The final process/docs command below passed both uncertainty regressions and documentation checks.

### WR-01: Child output limit is enforced after unbounded capture

**Files modified:** `tests/sdk/test_save_process.py`, `docs/native-save.md`  
**Commit:** `24a94769`  
**Applied fix:** The standard-library subprocess supervisor drains stdout and stderr concurrently, retains a bounded prefix per stream, and terminates/reaps children when the per-stream limit is exceeded. Timeout diagnostics are bounded too. Added output-flood and timeout-capture regressions; documented the 1 MiB per-stream bound.

**Review disposition:** Automated process/docs regressions pass; the independent re-review found no additional human verification necessary.  
**Verification:** The final process/docs command below passed the flood and timeout regressions.

## Follow-up Review Fixes (Iteration 2)

### WR-01: Retry stage logging can prevent a successful retry

**Files modified:** `tests/sdk/save_process.c`, `tests/sdk/test_save_process.py`, `docs/native-save.md`  
**Commit:** `935adde9`  
**Applied fix:** Retry I/O and ACK decisions use separate status results. Failed retry trace suffixes reset before another attempt, successful retry stages retain their complete order, and stage recording cannot gate sync, close, or ACK. No retry-attempt limit was added. A regression injects eight sync failures, enough to exceed the former 256-byte trace capacity, then requires a successful ninth sync/close/ACK with the final stage order intact.

**Review disposition:** Automated regression passes; the independent review requires no additional human verification.

### WR-02: FIFO save paths block before nonregular-file validation

**Files modified:** `tests/sdk/save_process.c`, `tests/sdk/test_save_process.py`, `docs/native-save.md`  
**Commit:** `f1de5bc3`  
**Applied fix:** The reader opens the slot with `O_NONBLOCK`, checks the descriptor with `fstat`, and rejects nonregular files before reading. The trusted-directory assumption is documented. A real temporary FIFO with no writer must exit with the explicit `invalid` outcome and a reaped child before the two-second parent timeout.

**Review disposition:** Automated FIFO regression passes; the independent review requires no additional human verification.

## Follow-up Verification (Iteration 2)

- `cmake --build --preset sdk-debug --target sdk_save_process` — passed after each source change.
- `python3 -m py_compile tests/sdk/test_save_process.py` — passed.
- `git diff --check -- docs/native-save.md tests/sdk/save_process.c tests/sdk/test_save_process.py` — passed before the commits.
- `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` — final run passed 10/10 process tests. `SAVE_DOCS` passed 150 assertions total; `save.docs-host-order` passed 32.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` — passed 1/1.

The repeated-sync regression observed eight injected failures followed by successful retry and ACK; its final trace exactly matches the initial publication prefix plus the complete successful retry order. The FIFO regression returned exit code 2 with `save.authoritative-read failed outcome=invalid`, was reaped, and did not time out.

Two intermediate docs-mode attempts after the retry code change failed only because the documentation phrase did not match the direct checker wording; the process suite passed 9/9 in both attempts. The documentation was clarified to state the same required behavior, and the final docs-mode run above passed. No whole-suite or unrelated gameplay campaigns were rerun.

## Supporting Integration Repairs

These are in-scope repairs for failures from the parent Plan 05-01 suite; they do not start Plans 05-02 through 05-04.

- **Native save package exports — commit `addbfef0`:** Added all six native save functions to the exact shared export contract. The moved-prefix C package consumer compiles, links, and calls all six functions against both shared and static packages. Added unit checks requiring each new symbol and consumer reference.
- **MVS durable identity — commit `82fd428b`:** Updated the existing MVS state-identity test to expect the enabled durable save identity (`1`); the diagnostic identity-disabled expectation remains `0`.

## Iteration 1 Verification

At the initial repair head `82fd428bd812b7914ff9830c66222e3a1c5b9567`, all three relevant profiles were configured and built:

- `cmake --preset sdk-debug` — passed.
- `cmake --build --preset sdk-debug --parallel 4` — passed.
- `cmake --preset sdk-release` — passed.
- `cmake --build --preset sdk-release --parallel 4` — passed.
- `cmake --preset owned-debug` — passed.
- `cmake --build --preset owned-debug --parallel 4` — passed.

Iteration 1 scoped rerun:

```text
ctest --preset owned-debug --no-tests=error -R '^(sdk_save_process|sdk_state_identity|sdk_state_exchange|sdk_package_build_shared|sdk_package_consumers_shared|sdk_package_consumers_static|owned_cpu_inventory_check)$' --output-on-failure
8/8 passed (including the sound-reference fixture dependency).
```

The fresh `sdk_state_exchange` run passed after both SDK profiles were rebuilt at the final code identity; the earlier failure was stale peer build provenance, not a behavioral mismatch. Package and identity repairs were also checked with:

- `python3 tests/consumers/test_exports.py` — 14/14 passed.
- `ctest --preset sdk-debug --no-tests=error -R '^(sdk_package_build_shared|sdk_package_consumers_shared|sdk_package_consumers_static)$' --output-on-failure` — 4/4 passed, including the sound-reference fixture dependency.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_state_identity$' --output-on-failure` — 1/1 passed.
- `python3 tests/sdk/test_save_process.py --mode docs --runner build/sdk-debug/sdk_save_process` — 8/8 process tests passed; `SAVE_DOCS` passed all reported checks, including host ordering and measured output bounds.
- `python3 -m py_compile tests/consumers/check_package.py tests/consumers/test_exports.py tests/sdk/test_save_process.py` — passed.
- `git diff --check` — passed before the final report was created.

The initial whole-suite result is preserved and remains a failed run: `ctest --preset owned-debug`, launched with the configured 600-second GSD timeout, exited 8 after 410.72 seconds with 89/94 tests passing. Its log remains at `build/sdk-debug/05-01-wave-tests.log`. Failures were the MVS identity expectation, stale SDK state-exchange peer provenance, stale owned CPU source manifest, and shared package build/consumer export allowlist. The scoped rerun above covers these failures after repair. The whole suite was not repeated to avoid rerunning unchanged expensive gameplay campaigns.

Iteration 1 verification ran in the main checkout. Iteration 2 verification ran at `f1de5bc37c3735b7996cb269a8ce9e8358f93469` with the targeted process harness build, process/docs command, and CTest above; the unrelated SDK and owned profiles were not rebuilt for these harness-only changes. No MSVC compiler was available or run. This report does not claim Windows platform verification or full Phase 05 acceptance. No later plan was started. The report itself is intentionally uncommitted for the parent workflow to handle.

---

_Updated: 2026-10-26T22:44:57Z_  
_Fixer: the agent (gsd-code-fixer)_  
_Iteration: 2_
