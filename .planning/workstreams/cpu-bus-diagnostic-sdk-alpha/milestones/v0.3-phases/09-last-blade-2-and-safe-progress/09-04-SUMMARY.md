---
phase: 09-last-blade-2-and-safe-progress
plan: "04"
subsystem: documentation-and-qualification
tags: [last-blade-2, receipt-validator, rights, ctest]
requires:
  - phase: 09-01
    provides: Selected LB2 profile, bounded route and first-party source evidence.
  - phase: 09-02
    provides: State compatibility, isolation and native-save process contracts.
  - phase: 09-03
    provides: Offline continuation/policy tooling and generated evidence.
provides:
  - Player documentation for selected LB2 layouts, controls, progress and save/state boundaries.
  - Production no-launch receipt/privacy validation with generated clean and known-bad controls.
  - Current source and rights provenance for Phase 09 documentation, tests and validator inputs.
affects: [09-05, LOAD-02, PLAY-02, FRONT-04, STATE-05]
actuals:
  tokens: 22290.75
  tasks: 2
  commits: 41
  plan_head_before: 7d4837697f69406bad6029ab71980ae505f94d32
  plan_head_after: 54b03806e0f84ac9546b6c2bd72bdc94efb12074
tech-stack:
  added: []
  patterns:
    - Generated evidence exercises the production validator without opening live receipts or launching RetroArch.
    - Changed first-party files receive ancestry-bound rights and source identities.
key-files:
  created: []
  modified:
    - README.md
    - docs/audio-contract.md
    - docs/evidence-schema.md
    - docs/first-play.md
    - docs/mvs-media.md
    - docs/native-save.md
    - docs/native-state.md
    - docs/rights-inventory.md
    - CMakeLists.txt
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tests/consumers/test_example_docs.py
    - tests/fixture/rights-manifest.json
    - tests/libretro/test_lb2_frontend.py
    - tests/libretro/test_retroarch_smoke.py
    - tests/mvs/test_mvs.c
    - tests/owned_cpu/test_timing.c
    - tests/sdk/test_save_process.py
    - tests/sdk/test_state_exchange.py
    - tests/tools/test_verify_playable.py
    - tools/mvs/qualify_local_lb2.py
    - tools/verify_sdk.py
key-decisions:
  - "Offline generated evidence does not close actual route, receipt or FRONT-04 acceptance."
  - "Keep Wave 4 offline-only; complete it only after the public suite and independent implementation review are clear."
  - "Do not mark LOAD-02, PLAY-02, FRONT-04 or STATE-05 complete from this offline plan."
requirements-completed: []
duration: 395min
completed: 2026-11-07
status: complete
---

# Phase 09 Plan 09-04: Offline LB2 documentation and validator Summary

Player guidance and generated-only LB2 receipt/privacy validation are committed. The full public CTest suite and independent review pass. Wave 4 is complete; actual receipt acceptance and FRONT-04 remain deferred to Wave 5.

## Performance

- Started from the authorized phase start record at 2026-11-07 15:44 UTC; the final build matrix and handoff checks completed at about 22:19 UTC (395 minutes elapsed).
- Tasks executed: 2.
- Files changed across the plan commits: 22, including the measured CTest timeout update in CMakeLists.txt.
- Original task ledger: 41 implementation/evidence commits. Twelve later acceptance-repair and review commits brought the execution head to 54b03806; the earlier summary commit is metadata and is not included in that count.

## Accomplishments

- Updated README and player/media/audio/evidence documentation for the selected LB2 profiles, ordinary Load Content flow, P1 controls, bounded claims, SRAM outcomes and state/save distinctions. README links to the detailed guide.
- Completed the no-launch production validator and generated clean/known-bad receipt and privacy controls. The tests retain independent route, audio, process, policy, source identity and privacy assertions; no live receipt or frontend result was opened or claimed.
- Refreshed first-party source/right identities after the approved documentation, validator and test-harness changes. The native-save current-source identity changed from 2d25e1d32e5f323e9ca31ada8611cac75f9fa90af35967f0bdcb2382f267ab3f to e4d98240730e746bc0c6c744aaa484cfac5f1da24e2839a6ab3e23c1e36889cd. The save evidence scope did not change.

## Offline verification and measured timings

| Check | Result | Wall time |
|---|---|---:|
| Final build matrix across owned-debug, owned-release, owned-asan-ubsan, owned-tsan, sdk-debug, sdk-release, sdk-asan-ubsan and sdk-tsan | All eight presets passed on final source; aggregate wall time | 15.6s |
| Focused Phase 09 CTest integration slice | 12/12 passed | 95.83s |
| LB2 frontend generated-validator unit module | 179 tests passed | 1.44s |
| Current docs/rights/public-content check | Passed | 27.72s |
| Owned CPU source inventory check | Passed | 0.13s |
| Focused source/exchange CTests, including docs contract, source identity and frontend registration | 5/5 passed | 72.54s |
| Targeted process identity rerun (`sdk_state_process`, `sdk_state_exchange`) | 2/2 passed after rebuilding stale owned-debug and SDK Release executables | 45.05s |
| Final full public serial CTest suite | 140/140 passed; qualification_runner completed within its 420-second timeout | 1184.94s |

The previous full-suite run stopped at test 96, qualification_runner, under a 300-second timeout and reported “sh: /bin/ps: Operation not permitted”. Raising only that CTest timeout to 420 seconds preserved the test and all assertions; the final run completed that case in 283.19 seconds. The test is registered from tests/tools/test_verify_playable.py. The full run also caught stale source identities in the owned-debug and SDK Release process executables; rebuilding owned-debug, sdk-debug and sdk-release refreshed those receipts. The targeted identity rerun passed, followed by the final full suite. All eight presets then rebuilt successfully. Non-owned-debug presets retain the existing configure warning that planning_security_register_consistency is omitted because the sibling workstream path is absent; owned-debug registers this check and the full suite passes it. No process check or acceptance criterion was removed or weakened.

Earlier full-suite attempts remain part of the execution record: 135/140 before confirmed fixture/API repairs; 138/140 with a stale native-save source identity; and 139/140 when qualification_runner exceeded its earlier timeout. Corrected source/rights rows and rebuilt executables are reflected in the passing final run. Earlier failures are preserved and not replaced as records.

The current documentation gate passed after the native-save identity correction. The earlier native-save suite run completed its public save observations but exited nonzero at the final documentation check because the recorded identity was stale; the corrected identity is documented above, and the final CTest save checks passed. No RetroArch or private receipt acceptance is implied.

## Independent review

The standard execute:post review examined all 22 scoped files and found no findings. See [09-REVIEW.md](09-REVIEW.md). The review and full public-suite gates are clear for this offline plan.

## Task commits

The original plan ledger measures 41 implementation/evidence commits from 7d4837697f69406bad6029ab71980ae505f94d32 through dd026936a5dda3f9ac9ee5d658935b9bb0433d15:

1. bb0ecb8e — document selected LB2 and evidence bounds
2. eafdefa6 — reject duplicate-key private receipts
3. 2658bf69 — validate private receipts without launch
4. 95e9544b — state exact P1 action mapping
5. 21e0d1ba — record validator test rights
6. 23684560 — bind current LB2 source rows
7. 189ef9f6 — refresh fixture rights digest
8. 476bb8c0 — clarify pending private acceptance
9. a70b58ab — clarify pending evidence wording
10. 12e3a24d — match archive-path contract
11. 79b9d972 — refresh LB2 documentation rights rows
12. 90b6f23e — bind fixture rights manifest digest
13. 2bdf4718 — refresh current source rights identities
14. 3bb013f8 — bind refreshed source manifest
15. 02d80f3c — close public fixture rights inventory
16. ebf4658e — reconcile Phase 09 docs and test contracts
17. 48b1f98c — refresh owned CPU source identities
18. 22323946 — refresh measured save source identity
19. 81dce5f0 — refresh current source rights manifest
20. 483ef026 — bind current source inventory
21. 4cf81225 — copy README linked guide in docs fixtures
22. f6a0953f — account for sanitized guide source identity
23. ee237130 — bind refreshed validator fixture rights
24. 339d503d — bind sanitized docs fixtures in temp repository
25. f43f0e51 — bind synthetic validator fixture source
26. cf3a74fd — restore SDK capability boundaries
27. b78bd6f3 — reconcile source inventory and test contracts
28. d9e06dfb — refresh ancestry-bound rights rows
29. ee5456dc — bind refreshed rights manifest
30. cb37a0fd — bind current frontend provenance inputs
31. bbd7160b — refresh verifier source rights rows
32. be7e2658 — bind current rights manifest digest
33. 5f791b72 — accept exact Phase 09 provenance rows
34. b28a75eb — refresh exact verifier source identities
35. 0f8a95e7 — bind exact rights manifest digest
36. ff5a4665 — bind current save source identity
37. cfd530f0 — refresh native-save rights row
38. 46c94d40 — bind native-save rights digest
39. 08aac664 — bind measured save matrix identity
40. abd4a4f2 — refresh measured save rights row
41. dd026936 — bind measured save rights digest

After the initial halted summary, twelve acceptance-repair/review commits
completed the timeout adjustment, current-source and rights refreshes, and
independent review updates. The final implementation/review head is
54b03806e0f84ac9546b6c2bd72bdc94efb12074.

## Deviations from plan

### Approved contract and test-harness corrections

- Added the README-linked guide to documentation fixtures. Positive transformed-guide tests now use a generated temporary repository with exact transformed bytes and matching rights identity; the production checker remains unchanged, and stale source digests still have a negative rejection check.
- Updated the SDK frontend source closure with the four Phase 09 inputs and the exact public provenance rows. Removed only the obsolete private-contract token expectation after confirming that the receipt-derived scene binding remains required by the validator and regression checks.
- Corrected focused stale SDK documentation expectations to the existing LB2 native-save contract. Updated the expected input mask from 0x000003ff to 0x000fffff because docs/mvs-media.md explicitly defines rejection only outside 0x000fffff; the board-I/O expectation was not changed to match observed behavior.
- Updated the illegal-opcode test from EORI.W to the still-unsupported EORI.L form, retaining fail-closed assertions. Refreshed the owned CPU source manifest through its existing procedure, including the changed test_timing.c digest.
- Updated the state-exchange assertion to require four source/target pairs per current profile, each with assertions, instead of a stale fixed total of eight pairs.
- Refreshed native-save docs to the measured current identity while preserving the prior value and evidence scope. Refreshed the first-party rights row and outer manifest digest for each affected tracked revision.
- Added an injected process-list spy to the generated no-launch validator test. Live route preflight and process checks remain unchanged.
- Earlier progress bookkeeping restored Plan 09-04 to unchecked while it was halted. The passing CTest gate and clean independent review now clear that halt; the final handoff marks 09-04 complete and updates Wave 4 progress without advancing to Wave 5.

These repairs changed documentation, validators, test expectations, source identities and rights metadata; they did not alter emulator behavior, relax acceptance thresholds, or add live evidence.

## Remaining scope and boundaries

- Actual LB2 receipt acceptance, current route/audio refresh, fresh-process continuation and both SRAM policies remain owned by 09-05. This plan used generated evidence only and did not open a live frontend or private receipt.
- Phase 09 and FRONT-04 remain incomplete. Phase 08's GUIHOLD and Phase 10's dependencies are unchanged. No requirement completion flags were changed; the host-pacing seed remains a future candidate.

## Handoff

Wave 4 is complete. Context can be cleared while preserving this checkout and ignored local evidence/settings. Keep ignored `local/qualification/phase09/execution.env`, private evidence and existing build evidence in place. Do not run phase verification, UAT, or Wave 5 until the user explicitly resumes actual acceptance after access conditions change. At that future boundary, the exact command is:

    $gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha

This selects only deferred actual acceptance; it does not start automatically from this completed offline step.

## Self-Check: PASSED

The summary file exists, its whitespace check passes, and all 41 original task commits plus twelve acceptance-repair/review commits are reachable from the recorded plan base. The summary metadata commit is not included in the task commit count above.
