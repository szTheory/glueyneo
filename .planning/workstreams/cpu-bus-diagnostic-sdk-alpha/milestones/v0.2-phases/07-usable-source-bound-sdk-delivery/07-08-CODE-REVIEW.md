---
phase: 07-usable-source-bound-sdk-delivery
plan: 07-08
reviewed_commit: f8de2a97b448a396ac397030f64332ff195cc5d9
base_commit: 7e8de35d6e616d92b9b42f39c8bfac508e614b26
diff_sha256: b757c784a59de197b01559ee1d4574385a39ad65621efbcf11a133f60402f9bc
depth: targeted exact-head Windows path serialization regression review
files_reviewed: 8
files_reviewed_list:
  - CMakeLists.txt
  - tests/mvs/test_mvs_qualification.py
  - tools/mvs/qualify_local_boot.py
  - docs/native-save.md
  - docs/rights-inventory.md
  - tests/fixture/rights-manifest.json
  - docs/history-allowlist.json
  - tests/libretro/test_retroarch_smoke.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 07 Plan 07-08: Code Review Report

**Reviewed:** `f8de2a97b448a396ac397030f64332ff195cc5d9`  
**Compared with:** `7e8de35d6e616d92b9b42f39c8bfac508e614b26`  
**Diff SHA-256:** `b757c784a59de197b01559ee1d4574385a39ad65621efbcf11a133f60402f9bc`  
**Status:** clean, no findings

The Windows regression now injects a `UnicodeDecodeError` at the subprocess
execution seam because the Windows child process did not reproduce that
decoder error. The production call path catches `UnicodeError`, marks the
invocation `uncertain`, writes the bounded `native_qualification_failed`
receipt, and returns failure. Assertions require that exact durable receipt,
one runner attempt, and no output-derived bytes or temporary path in the
receipt. The POSIX branch still exercises invalid bytes through a real child.
The test does not alter production acceptance logic.

The accompanying rights-inventory digest
`e83136cc2b99ead4d2a6abf37a53770c73db956da5508326409405fbefb91b50` matches
the test file, with source revision `fa32edf2f1325da16852d2ff5b50379892a3ea35`.
The generated history allowlist check
`python3 tools/verify_playable.py --history-allowlist ci --base
b6319a251c535e24d214745396ca7e8e1fb92177` passes and reports all 68 rows
current.

The frontend audio test now derives its positive interval lower bound from
the file's stored `st_mtime_ns`, avoiding filesystem timestamp-rounding
flakiness, and separately confirms that setting `started_ns` to `mtime + 1`
is rejected. This matches the production parser's inclusive freshness check
against the observed timestamp and does not weaken its bounds. The updated
rights-manifest and rights-inventory rows for
`tests/libretro/test_retroarch_smoke.py` both record SHA-256
`aea20e3ac7a4eb4272fc48bbb1e91d74cece891cb7c85278290ebefe67355d9b`, matching
the source bytes. The history allowlist freshness check remains current at
68 rows.

The current delta serializes production importer, qualifier, and evaluator
identity paths with `Path.as_posix()`. That matches the contract's canonical
absolute POSIX-style representation (including Windows drive paths), while
identity reads rehydrate paths through `Path` and command execution receives
an argv element without shell parsing. The updated tests assert this
representation for real configured paths; the frozen replay fixture also
serializes its calibration report path with `as_posix()`. The qualification
test's rights digest matches its bytes, and the history allowlist check passes
with all 68 rows current.

This delta applies the same canonicalization to explicitly synthetic importer
identity production and command revalidation. The identity remains marked
`synthetic`, exact-file and digest checks are unchanged, and the regression
asserts both the canonical path and digest. Its rights row and history pin
match the current test source. The earlier production Windows path tests
remain in the same reviewed tree.

The new `PureWindowsPath` regression verifies slash canonicalization for
production importer/qualifier identities, the canonical importer command,
and both synthetic identity creation and command validation. It is included
in the registered `positive` test suite used by `mvs_import_contract`. The
test uses a fixed absolute drive path containing spaces and verifies path plus
digest without relaxing the production resolver's file, identity, or digest
checks. The rights row matches the test source bytes; the history allowlist
check passes with 68 current rows.

The previously reviewed Windows report path publishes its flushed,
same-directory temporary file with `os.rename` to retain atomic no-replace
behavior; other platforms retain the hard-link publication path. The earlier
invalid-output regression and the maximum-horizon timeout changes remain
bounded: 240 seconds for the Windows child and 300 seconds for its MSVC CTest,
with the original 3,600-frame acceptance criteria unchanged.

The candidate worktree was clean at the reviewed HEAD. This reviewer ran the
history-allowlist freshness check but did not run source tests; this is a
read-only review of the targeted delta and metadata consistency.

## Narrative Findings (AI reviewer)

No actionable defects found in the reviewed delta.

_Reviewer: gsd-code-reviewer (independent)_
