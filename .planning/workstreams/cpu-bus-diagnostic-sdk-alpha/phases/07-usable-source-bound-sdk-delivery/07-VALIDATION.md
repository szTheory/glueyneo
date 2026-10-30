---
phase: "07"
slug: "usable-source-bound-sdk-delivery"
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-10-28"
validated: "2026-10-29"
---

# Phase 07 — Validation Strategy

This is the executed coverage map for Phase 07's nine plans and eighteen tasks.
All eighteen planned task checks map to existing behavioral tests and passing
producer evidence. Validation covers test coverage; it does not accept the
phase. Named goal verification remains a separate step.

The package and protected-delivery evidence is bound to public source commit
`d030ad1125610fb80ed829bdb3157e589289b53b`, release `v0.2.3`, and receipt
`07-DELIVERY-RECEIPT.json`. The receipt verifier repair is separate private
tooling at `35275041241437baf4d4730903f5203f97ae61a1`; it does not change the
released source or artifact mapping.

## Test Infrastructure

| Property | Value |
|---|---|
| Framework | C17, CMake/CTest, Unity, and Python standard-library tests |
| Configuration | `CMakePresets.json`, root `CMakeLists.txt`, `tools/verify_sdk.py` |
| Focused coverage | Existing installed-consumer, evidence, sanitizer, docs, archive, content, CI-policy, and release-identity tests listed below |
| Current published source | `d030ad1125610fb80ed829bdb3157e589289b53b`, SDK `v0.2.3` |
| Protected delivery | Workflow run `40959180494`, attempt 1; three staged and three anonymous-published platform consumer rows |
| Downloaded consumer result | Six platform/distribution rows, 78 required cases, seven producer jobs, five public assets; live receipt verification passed |
| Required hosted checks | Current-main run `40959180518`; all seven lanes passed, including `linux-clang-sanitizer`, with 1,163,145 aggregate assertions |
| Current audit commands | `python3 tests/consumers/test_delivery_contract.py --mode unit` and `python3 tests/consumers/test_delivery_contract.py --mode verify --receipt .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json` |

The live receipt verifier was run during this audit. It returned `status: pass`,
source `d030ad1125610fb80ed829bdb3157e589289b53b`, version `0.2.3`, six platform
rows, 78 case rows, seven producer jobs, five public assets, and receipt digest
`b045791bbc8f1d21aff548612d05b498105f21f6540ef2fb6151d83a71f199ee`. The
separate verifier unit suite passed 29/29. The package's broader release and CI
campaigns were taken from their exact producer records; no duplicate package
download campaign or unchanged full local rebuild was started for this audit.

## Per-Task Verification Map

| Task | Requirement | Test type and observable behavior | Automated command actually run / producer evidence | Status |
|---|---|---|---|---|
| 07-01-01 | DOC-03 | Installed independent owners compare meaningful guest, cycle, full video, and PCM continuation; omission and private-input controls fail. | `python3 tests/consumers/test_continuation_install.py --variant static --mode instance`; producer tracer passed 3/3, then static/shared installed continuation CTests passed 2/2. The downloaded release consumers also exercised both linkages on Linux, macOS, and Windows. | green |
| 07-01-02 | DOC-03 | A destroyed producer and fresh reader reproduce continuation; invalid import leaves future output usable; wrong-input, omitted-restore, and corrupted-trace controls are detected. | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^sdk_example_continuation_(static|shared)$' --output-on-failure`; 2/2 CTests passed. | green |
| 07-02-01 | DOC-03 | Distinct guest-written save values change public guest output after fresh-process import; wrong/omitted import controls fail. | `python3 tests/consumers/test_persistence_install.py --variant static --mode full` and `--variant shared --mode full`; 11 tests / 363 assertions and 11 tests / 385 assertions passed respectively. Downloaded portable save consumers passed on all three platforms. | green |
| 07-02-02 | DOC-03 | The installed sample writer publishes before ACK; invalid/repeated slots, uncertain publication, transitions, explicit reopen/discard, and unsupported-host claims are tested. | `python3 tests/consumers/test_persistence_install.py --variant static --mode faults`; 4 tests / 202 assertions passed, exercising all nine writer fault stages. The published host-file route passed on macOS and is explicitly unsupported on Linux and Windows. | green |
| 07-02-03 | DOC-03 | Relocated static/shared examples use no source/build fallback; route membership and positive denominators are exact. | `cmake --preset owned-debug && cmake --build --preset owned-debug && ctest --preset owned-debug --no-tests=error -R '^sdk_example_persistence_(static|shared|faults)$' --output-on-failure`; 3/3 CTests passed. | green |
| 07-03-01 | EVID-06 | Matrix, source, Unity, runtime-artifact, and importer non-object/mixed rows produce stable errors; valid and order controls remain intact. | `python3 tests/sdk/test_evidence.py --all && python3 tests/sdk/test_matrix_evidence.py`; 40 named evidence cases / 782 assertions and 15 matrix tests passed. The evidence suite passed 33 generated controls / 768 assertions. | green |
| 07-03-02 | EVID-06 | Manifest source/dependency/file/fixture rows reject malformed members before use; canonical bytes, frozen receipts, and exact unique case inventory are preserved. | `python3 tests/sdk/test_evidence.py --all && python3 tests/sdk/test_matrix_evidence.py`; the named manifest/cardinality/precision/canonical controls passed, as did the verifier inventory and evidence producer checks. | green |
| 07-04-01 | BUILD-05 | Relocated installed C and C++ consumers load runtime/chip objects and run meaningful work; removed sanitizer usage fails at final link; NONE packages stay uninstrumented. | `python3 tests/sdk/controls.py --installed-sanitizers --mode ADDRESS_UNDEFINED && python3 tests/consumers/test_exports.py`; AppleClang installed C/C++ and NONE controls passed locally. The required Linux Clang route passed in current-main run `40959180518`. | green |
| 07-04-02 | BUILD-05 | ASan+UBSan and TSan use separate routes; exact C/C++/negative/NONE inventory is enforced, and ordinary static/shared consumers remain usable. | `python3 tools/verify_sdk.py --suite sanitizer --lane linux-clang-sanitizer`; the exact named hosted lane passed in current-main run `40959180518`. Local AppleClang verification also passed its separate modes; it is not substituted for Linux evidence. | green |
| 07-05-01 | DOC-03, BUILD-05 | Delivered guide commands build and run staged static/shared consumers without network/source fallback; missing-helper and safe-slot failures are observable. | `python3 tests/consumers/test_example_docs.py --mode commands`; 28 commands, 12 result records, 143 assertions passed. | green |
| 07-05-02 | DOC-03, BUILD-05 | Four support matrices stay distinct; compatibility identities and lifecycle/frontend limitations reject misleading claims. | `python3 tests/consumers/test_example_docs.py --mode contracts && python3 tests/consumers/test_exports.py`; 3 contract tests / 13 mutation controls and 18 export tests passed. | green |
| 07-06-01 | DEL-06, DOC-03, EVID-06 | Extracted archives build offline and relocated examples run with their shipped closure; missing helper/recipe/notice and archive/digest boundary controls fail. | `python3 -m unittest discover -s tests/consumers -p test_check_package.py && python3 tools/verify_sdk.py --suite release-consumer`; final source/archive consumer suite passed 22/22 after rights reconciliation; staged and downloaded release consumers passed all six platform/distribution rows. | green |
| 07-06-02 | DEL-06, DOC-03, EVID-06 | Runtime/example path changes route through required CI; exact evidence/example inventories reject empty or partial selection. | `python3 -m unittest discover -s tests/workflow -p test_ci_policy.py && python3 tools/verify_sdk.py --suite evidence && python3 tools/verify_sdk.py --suite release-consumer`; CI-policy 2/2, evidence 33 cases / 768 assertions, release-consumer 22/22. Current-main CI run `40959180518` passed all seven lanes. | green |
| 07-07-01 | DEL-06 | Rights/source/notice inventories and bounded scanner reject missing, stale, malformed, or over-limit inputs; final scan binds intended public bytes. | `python3 tools/verify_sdk.py --suite public-content`; content controls passed 27/27. Final selected-public-source report at `d030ad1125610fb80ed829bdb3157e589289b53b` passed over 227 source files / 11,724,040 bytes, 116 rights entries, four archives, six logs, and 1,611 selected-history files / 47,021,837 bytes with private refs excluded. | green |
| 07-08-01 | DEL-06 | Release identity, trusted/untrusted authority separation, exact source mapping, unique runner-qualified jobs, and downloaded examples are checked. | `python3 tests/consumers/test_delivery_contract.py --mode unit` (run in this audit), release-identity/recovery tests, and `python3 tools/verify_sdk.py --suite release-consumer`; unit suite passed 29/29, and the exact main CI and release producer checks passed. | green |
| 07-08-02 | DEL-06 | Actual published source/artifact identity, platform jobs, downloaded bytes, consumer cases, public refs, and rights/content evidence are checked against live producers. | `python3 tests/consumers/test_delivery_contract.py --mode verify --receipt .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-DELIVERY-RECEIPT.json` (run in this audit); live verification passed with 6 platform rows / 78 case rows / 7 producer jobs / 5 assets. | green |

## Gap Repair 07-09 — Executed Coverage

| Task | Requirement | Test type and observable behavior | Executed evidence | Status |
|---|---|---|---|---|
| 07-09-01 | DOC-03 | Integration: exact recurring docs selection; real stale-matrix child, failure/timeout/redaction and both CLI handoffs | Focused unittest 14/14; contracts 9/9; exact five-test registration; docs CTest 5/5; default/hosted CI-policy pass, each executing six routing/handoff controls; wrong child counts rejected | green |
| 07-09-02 | DOC-03, DEL-06 | Integration: observed final save identity in both rows; current bytes/matching ancestor provenance; unchanged receipt | Save CTest 7 cases / 2,184 assertions; observations 19 tests / 1,308 assertions; public-content 27/27; revision negatives/current checks 2/2; --check-docs pass | green |

The installed coverage classifier reports both 07-09 deliverables auto-covered,
with no errors and no human-only item. Harness review is clean. Existing sixteen
task mappings retain their original execution identities; these two rows add
current local repair evidence, not a new release or platform qualification.

## Preserved Outcomes and Scope Limits

- The failed v0.2.2 downloaded-consumer qualification and cancelled unchanged
  retry remain failures in the record. They are not counted as passes; the
  corrected v0.2.3 release passed its own protected staged and published gates.
- The selected sanitized public history scan passed at the exact released
  source and excluded private refs. A separate scan over the larger private
  local history stopped at its configured aggregate-byte limit; that local
  failure is not represented as a full-history pass.
- The source and rights scans establish byte identity and scanner coverage,
  not legal permission. The phase's independent review records are
  content-only and state `origin_authenticated: false`.
- Portable continuation and save consumers passed on Linux x86_64, macOS
  arm64, and Windows x86_64. Host-file save commits are evidenced only on the
  tested macOS/APFS runner; Linux and Windows explicitly report unsupported.
  No physical power-loss guarantee is established.
- This audit qualifies the published source/artifacts and separately
  identified receipt verifier only. It does not qualify later private local
  runtime/gameplay changes or broaden hardware/platform compatibility.

No required human-only verification remains for the machine-observable Phase
07 requirements. The unsupported platform outcomes above are explicit scope
limits, not skipped requirements.

## Validation Sign-Off

- [x] All sixteen executed tasks are mapped to sixteen automated behavior checks.
- [x] Every mapped behavior has an existing test and passing recorded producer evidence.
- [x] The required Linux Clang sanitizer lane passed on its named hosted runner.
- [x] The published source, artifacts, current-source CI and exact producer matrix were verified.
- [x] Historical failures and unsupported/unknown scope remain visible and are not counted as passes.
- [x] No implementation files were modified by this validation audit.
- [x] Nyquist compliance is assessed from executable tests and actual producer outcomes.

**Nyquist disposition:** compliant for all sixteen Phase 07 tasks. Phase
acceptance is pending the separate named goal-verification step.

## Validation Audit 2026-10-29

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 16 |
| Escalated | 0 |

## Validation Audit 2026-10-30

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
| Tasks covered | 18 |

## Gap Execution Regression Gate

Configured full run: 116/119 in 437.33 s; three source-metadata/build-freshness
failures preserved. Targeted repair rerun: 3/3 in 19.64 s. See 07-REGRESSION.md
for commands, initial failures, affected rebuilds and the sole inventory-row
correction. This is combined passing evidence for 119 tests, not a second green
full run. No coverage criterion was weakened.

## Validation Audit 2026-10-30

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
