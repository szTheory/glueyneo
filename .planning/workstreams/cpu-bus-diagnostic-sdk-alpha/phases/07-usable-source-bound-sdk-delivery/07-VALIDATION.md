---
phase: "07"
slug: "usable-source-bound-sdk-delivery"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-10-28"
---

# Phase 07 — Validation Strategy

Planning contract only. No implementation, current-source runtime qualification,
platform admission or release pass is established by this document.

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | Existing CMake/CTest, Unity and Python standard-library harnesses |
| Configuration | CMakePresets.json, root CMakeLists.txt and tools/verify_sdk.py |
| Quick evidence check | `python3 tools/verify_sdk.py --suite evidence` |
| Build | `cmake --preset owned-debug && cmake --build --preset owned-debug` |
| Full suite | `ctest --preset owned-debug --no-tests=error --output-on-failure` |
| Package/source routes | `python3 tools/verify_sdk.py --suite public-content` and `python3 tools/verify_sdk.py --suite release-consumer` |
| Instrumented route | `python3 tools/verify_sdk.py --suite sanitizer --lane linux-clang-sanitizer` on its capable runner |
| Runtime | Unmeasured for Phase 07; measure task, critical-path and runner costs during execution |

## Sampling Rate

After each task, run its focused automated command and require a nonempty test
selection. After each wave run the affected suites; before phase acceptance run
the current-source regression and package routes. Serialize commands rebuilding
the same output tree. A target feedback budget of 120 seconds applies to small
boundary tests; builds, fixture generation and downloaded consumers have bounded
supervisors and measured durations rather than an invented latency guarantee.

## Per-Task Verification Map

Every row below is a planned check, not execution evidence. New commands/test
registrations are created by their owning task before verification. All commands
assume the checkout root; CTest invocations use `--no-tests=error`. The exact
observable failure signals are in each task immediately after its verify block.

| Task | Wave | Requirement | Test type | Automated route | Availability / creation | Threat Ref | Status |
|---|---|---|---|---|---|---|---|
| 07-01-01 | 1 | DOC-03 | integration | `python3 tests/consumers/test_continuation_install.py --variant static --mode instance` | New installed supervisor/target here | T-07-01, T-07-02, T-07-03 | pending |
| 07-01-02 | 1 | DOC-03 | e2e | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^sdk_example_continuation_(static\|shared)$' --output-on-failure` | Process expansion; CTests created 07-01-01 | T-07-01, T-07-02, T-07-03 | pending |
| 07-02-01 | 2 | DOC-03 | e2e | `python3 tests/consumers/test_persistence_install.py --variant static --mode portable` | New public guest/sample/supervisor here | T-07-04, T-07-05, T-07-06, T-07-07, T-07-08 | pending |
| 07-02-02 | 2 | DOC-03 | integration | `python3 tests/consumers/test_persistence_install.py --variant static --mode faults` | Production helper/fault mode here | T-07-04, T-07-05, T-07-06, T-07-07, T-07-08 | pending |
| 07-02-03 | 2 | DOC-03 | e2e | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^sdk_example_persistence_(static\|shared\|faults)$' --output-on-failure` | New CTest registrations here | T-07-04, T-07-05, T-07-06, T-07-07, T-07-08 | pending |
| 07-03-01 | 2 | EVID-06 | unit | `python3 tests/sdk/test_evidence.py --all && python3 tests/sdk/test_matrix_evidence.py` | Existing Python routes; new row vectors here | T-07-09, T-07-10, T-07-11 | pending |
| 07-03-02 | 2 | EVID-06 | unit | `python3 tests/sdk/test_evidence.py --all && python3 tests/sdk/test_matrix_evidence.py` | Existing Python routes; new manifest/inventory controls | T-07-09, T-07-10, T-07-11 | pending |
| 07-04-01 | 3 | BUILD-05 | integration | `python3 tests/sdk/controls.py --installed-sanitizers --mode ADDRESS_UNDEFINED && python3 tests/consumers/test_exports.py` | New installed-sanitizer mode and C++ runtime target | T-07-12, T-07-13, T-07-14 | pending |
| 07-04-02 | 3 | BUILD-05 | integration | `python3 tools/verify_sdk.py --suite sanitizer --lane linux-clang-sanitizer` | Existing capable Linux lane; new exact installed cases | T-07-12, T-07-13, T-07-14 | pending; capable runner required |
| 07-05-01 | 4 | DOC-03, BUILD-05 | e2e | `python3 tests/consumers/test_example_docs.py --mode commands` | New guide/command supervisor here | T-07-15, T-07-16, T-07-17 | pending |
| 07-05-02 | 4 | DOC-03, BUILD-05 | integration | `python3 tests/consumers/test_example_docs.py --mode contracts && python3 tests/consumers/test_exports.py` | Contract mode added here; existing exports route | T-07-15, T-07-16, T-07-17 | pending |
| 07-06-01 | 5 | DEL-06, DOC-03, EVID-06 | e2e | `python3 -m unittest discover -s tests/consumers -p test_check_package.py && python3 tools/verify_sdk.py --suite release-consumer` | Existing archive routes; new closure/resource/exactness controls | T-07-19, T-07-20, T-07-21, T-07-22 | pending |
| 07-06-02 | 5 | DEL-06, DOC-03, EVID-06 | integration | `python3 -m unittest discover -s tests/workflow -p test_ci_policy.py && python3 tools/verify_sdk.py --suite evidence && python3 tools/verify_sdk.py --suite release-consumer` | Existing routes; new exact source/test/routing inventory | T-07-19, T-07-20, T-07-21, T-07-22 | pending |
| 07-07-01 | 6 | DEL-06 | integration | `python3 tools/verify_sdk.py --suite public-content` | Existing public-content route; full rights/scanner boundary controls | T-07-18, T-07-27 | pending |
| 07-08-01 | 7 | DEL-06 | integration | `python3 tests/consumers/test_delivery_contract.py --mode unit && python3 -m unittest discover -s tests/workflow -p test_release_identity.py && python3 -m unittest discover -s tests/workflow -p test_release_recovery.py && python3 tools/verify_sdk.py --suite release-consumer` | New delivery contract script; existing protected release routes | T-07-23, T-07-24, T-07-25, T-07-26 | pending |
| 07-08-02 | 7 | DEL-06 | e2e | `python3 tests/consumers/test_delivery_contract.py --mode verify --receipt .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json` | Verifier created 07-08-01; actual receipt from protected release in execute-phase | T-07-23, T-07-24, T-07-25, T-07-26 | pending actual execute-phase delivery |

T-07-SC is the shared reserved supply-chain threat in every plan. No package
installs/new dependencies are planned. All other IDs are unique across Phase 07.
ASVS level 1 is scoped to the applicable native/tooling trust boundaries; high
severity findings block, and this is not a native ASVS conformance claim.

## Dependencies and mutable resources

Wave 1: 07-01. Wave 2: 07-02 and 07-03. Wave 3: 07-04, depending on both
Wave 2 plans. Wave 4: 07-05. Wave 5: 07-06. Wave 6: 07-07. Wave 7: 07-08.
The only parallel pair has disjoint files; 07-03's focused commands do not
rebuild/collect mutable build artifacts. Integrated evidence runs after Wave 2.
Serialize all commands that rebuild the same output tree. Plan 07-08-02 performs
actual protected automated release qualification within authorized execute-phase
under AGENTS.md standing PR/merge/release authority, after current-source targeted
code/security/review/required checks and existing protected gates pass. It does
not invoke named verify-work/ship workflows. Actual source/artifact evidence is
required before completion; unavailable credentials/runners/rights stay narrow
blockers. Refresh affected rights/provenance after 07-08 source edits and repeat
final-current-source scans before publication. End execute with a named pause
and $gsd-verify-work 07 --ws cpu-bus-diagnostic-sdk-alpha; do not auto-start it.

## Edge and prohibition coverage

All seven spec-less edge findings are accounted for in COVERAGE.md. Six have
explicit testable truths/actions; BUILD-05's unclassified detector finding is a
flagged assumption with concrete C/C++ runtime/negative/NONE checks, not an
auto-resolved backstop. Machine-checkable prohibitions in plan frontmatter carry
`verification: test` and exact enforcing task/test names. Their status is pending
until those tests run; a typed plan entry alone does not establish a pass.

## Wave 0 Requirements

No new framework or dependency. Each owning task introduces its regression
before claiming the corresponding behavior: malformed-row vectors and inventory,
real installed C/C++ sanitizer consumers with a missing-usage control, public
guest-output example oracles and subprocess checks, and shipped-command/archive
closure checks. Plans must name their new files, creation dependency, exact
command, observable failure signal and explicit test-tier prohibition enforcement.

## Manual-Only Verifications

None planned for machine-observable criteria. Unavailable credentials, missing
platform/runtime support, rights or physical evidence remain blocked/unknown;
they cannot be converted into passes. Do not invent a ceremonial approval or
repeat unchanged accepted private/frontend campaigns. Stop at the named GSD
step boundaries even when all checks are automated.

## Validation Sign-Off

- [ ] All actual tasks mapped to automated commands and threat references
- [ ] New test references have creation dependencies
- [ ] No three consecutive tasks lack automated verification
- [ ] Every runnable automated command states its failure signal
- [ ] Final consumer checks force loaded runtime/chip objects, not only archive creation
- [ ] Current public source, inventories, source commands and downloaded bytes checked
- [ ] Actual outcomes, failures, unknowns and measured costs recorded
- [ ] Nyquist compliance assessed from execution evidence

Approval: pending execution and validation; planning creates no passing result.
