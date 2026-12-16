---
phase: "07"
status: passed
initial_tests: 118
initial_passed: 115
initial_failed: 3
repaired_tests: 3
qualification_cases: 198
---

# Phase 07 — Regression Gate

The configured `ctest --preset owned-debug` gate was run one-shot under the
installed 600-second supervisor, after a current configure/build. It finished
in 431.12 seconds: 115/118 passed and three failed. Both failed runs remain
retained; they were not replaced with green output.

## Repairs and final outcomes

| Test | Initial cause | Repair | Final result |
|---|---|---|---|
| `sdk_state_exchange` | Configured `build/sdk-debug` and `build/sdk-release` runners carried stale source identity | Reconfigure/build both real SDK presets; no acceptance change | PASS, 19.70 s; real Debug/Release process exchange |
| `owned_cpu_inventory_check` | Current manifest still hashed the pre-Phase-07 CMake file | Regenerate and assert exactly one changed SHA-256 field for `CMakeLists.txt`; runtime and acceptance records unchanged | PASS, 31 fields / 10 compiled sources, 0.15 s |
| `qualification_runner` | Copied docs omitted nested manifest sources; minimal provenance fixtures omitted checked-head authority | Copy exact nested source bytes/modes and exact Git allowlist blob/mode or absence for each checked revision | PASS, 198 Python tests, 246.41 s CTest, unchanged 300-second limit |

The first fixture repair passed 37 focused tests in 124.789 seconds. Its full
rerun passed 197/198 but revealed that an ancestry negative checked HEAD's
parent while retaining HEAD's changed allowlist. The next repair materializes
the parent's exact authority for that negative and restores HEAD's authority
for the inventory negative. That named test passed in 21.661 seconds, followed
by the complete 198-case green qualification rerun.

No runtime source, production validation, existing skip, golden observation or
acceptance criterion was changed. Independent read-only reviews of both
fixture diffs and the one-field inventory refresh found no actionable findings.
35 prior-phase test paths were collected from the Phase 04–06 verification
reports; the configured full regression selection registered 118 CTests.
All 118 now have passing evidence: 115 unchanged passes from the original full
run, the two repaired checks from the targeted three-test rerun, and the final
complete qualification-suite pass. This does not claim a second full 118-test
run was performed.

## Separate evaluation revision

Published v0.2.3 remains immutable at
`d030ad1125610fb80ed829bdb3157e589289b53b`. Its CI 40959180518 and release
40959180494 passed before this local regression closure. The actual receipt's
223-path mapping continues to use frozen local source `b4cd0b59` and the actual
public release tree, not mutable local HEAD.

Local evaluation repairs are commits `03eb6446` (fixture/inventory repair) and
`291f05c2` (ancestry-negative authority), with exact local rights-row/history
pin updates `a095369b` and `dd627a16`. The changed qualification test is included
in the shipped source closure; these are separately identified post-publication
evaluation repairs, not a claim that the immutable archive contains them. The
private live delivery verifier repair remains `3527504`. SDK consumer/runtime
producer results and published package bytes were unchanged.

The current test helper is SHA-256
`229b2aa33e2f50ce913ed018f0776a41ce8945da5da76431af3b5762796e9a7c`.
Rights/provenance were refreshed from actual immutable Git bytes and canonical
row pins, and current rights/source-identity checks returned no errors.

## Retained local logs

Logs stay ignored/local and are not public artifacts. Hashes identify retained
outputs; they do not grant redistribution rights.

| Relative log | SHA-256 |
|---|---|
| `build/07-phase-regression.log` | `48cc08ebb3d65732f1fd44e106b2d9ef790525d930c6d2faede2b730f7754270` |
| `build/07-fixture-repair-focused.log` | `b740c8fa8858ef0957e26ba4915b07565e22b6d4002772f6d8b407773d12b4dd` |
| `build/07-phase-regression-repair.log` | `cacb3f2faf218ece6f846020a8f3f37948b8c0f4fbf3cb664938fa03b090e6f2` |
| `build/07-fixture-parent-authority.log` | `c64142320fd5b2fd6496b7c9cb782a84b89cb81834dca7954d2792329d09a983` |
| `build/07-phase-regression-final.log` | `936085942a1b2b8974a47d3f0a9304ad4158004c0fa346902263ce50eb48e838` |

The code-review warning WR-01 is separately deferred in
`07-REVIEW-DISPOSITION.md`; it is not a new regression or an unrecorded pass.

## Gap Repair 07-09 — Configured Regression Gate

The configured `ctest --preset owned-debug` ran all 119 registered tests under
the 600-second installed supervisor. The preserved full result is **116/119**
in **437.33 seconds**, in `build/07-09-phase-regression.log`. Three failures:

- `sdk_state_process`: the owned-debug witness retained an older source-content
  identity. Reconfigured/rebuilt the affected target after final fixture metadata.
- `sdk_state_exchange`: the SDK Debug/Release witnesses had different stale
  source-content coverage. Reconfigured/rebuilt `sdk_state_process` for both
  existing full-SDK presets; no runtime or acceptance assertion changed.
- `owned_cpu_inventory_check`: its existing CMake source row still fingerprinted
  pre-registration bytes. The sole mismatching row was updated to the actual
  committed CMake file; all other source rows and semantics were retained.

The targeted serial rerun of these three exact CTests passed **3/3 in 19.64 s**
(`build/07-09-targeted-regression.log`). The manifest check also separately passed
31 owned fields / 10 compiled sources / zero mutable globals and callback owner
mutation. The 116 unchanged full-run passes plus these three current targeted
passes cover all 119 registered tests; **no second full-run green is claimed**.
The initial failures and their state-exchange JSON evidence remain preserved.

The additional inventory edit is an in-scope source-metadata repair under the
execute deviation rule, not a golden/criterion change. The policy-only WR-02
repair and this inventory correction do not change `SAVE_SOURCE_PATHS` or the
final observed save digest. Fresh save evidence in 07-09-SUMMARY.md remains
applicable. No new sanitizer, GUI, private scenario or release campaign ran.


## Current-source resumption — 2026-10-30

After the reviewed helper-origin source/test repair and exact rights pins,
the configured full one-shot regression passes **119/119**, zero failures,
in **516.06 seconds**, with two workers and the installed 600-second bound.
The current configure/build and both full-SDK exchange witnesses were refreshed
before this settled run. The complete qualification runner passes in 257.56
seconds. No acceptance condition or test timeout was relaxed.

The two obsolete earlier attempts were interrupted (exit 130) and remain
failed/incomplete evidence, not partial green runs. Current local source is
`48fb229535c30d65b61cc0192b6511f0a4b836f3`; immutable public v0.2.3 is unchanged.
[07-RESUMPTION-EVIDENCE.json](07-RESUMPTION-EVIDENCE.json) binds the exact log,
all fresh focused checks and original failures. Its log/source hashes were
checked against disk. No new hosted lane or release campaign ran.
