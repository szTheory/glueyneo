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
  plan_head_after: dd026936a5dda3f9ac9ee5d658935b9bb0433d15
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
  - "Keep the Phase 09 plan halted until the public suite and independent implementation review are clear."
  - "Do not mark LOAD-02, PLAY-02, FRONT-04 or STATE-05 complete from this offline plan."
requirements-completed: []
duration: 271min
completed: 2026-11-07
status: halted
---

# Phase 09 Plan 09-04: Offline LB2 documentation and validator Summary

Player guidance and generated-only LB2 receipt/privacy validation are committed. The current-source offline controls pass, but the plan is halted because the final public CTest run timed out in qualification_runner and independent review is still pending.

## Performance

- Started from the authorized phase start record at 2026-11-07 15:44 UTC; this summary was prepared at about 20:15 UTC (271 minutes elapsed).
- Tasks executed: 2.
- Files changed across the plan commits: 21.
- Plan commits measured from the persisted ledger: 41.

## Accomplishments

- Updated README and player/media/audio/evidence documentation for the selected LB2 profiles, ordinary Load Content flow, P1 controls, bounded claims, SRAM outcomes and state/save distinctions. README links to the detailed guide.
- Completed the no-launch production validator and generated clean/known-bad receipt and privacy controls. The tests retain independent route, audio, process, policy, source identity and privacy assertions; no live receipt or frontend result was opened or claimed.
- Refreshed first-party source/right identities after the approved documentation, validator and test-harness changes. The native-save current-source identity changed from 2d25e1d32e5f323e9ca31ada8611cac75f9fa90af35967f0bdcb2382f267ab3f to e4d98240730e746bc0c6c744aaa484cfac5f1da24e2839a6ab3e23c1e36889cd. The save evidence scope did not change.

## Offline verification and measured timings

| Check | Result | Wall time |
|---|---|---:|
| Final build matrix across owned-debug, owned-release, owned-asan-ubsan, owned-tsan, sdk-debug, sdk-release, sdk-asan-ubsan and sdk-tsan | All eight presets passed on final source; aggregate wall time | 24.4s |
| Focused Phase 09 CTest integration slice | 12/12 passed | 95.83s |
| LB2 frontend generated-validator unit module | 179 tests passed | 1.44s |
| Current docs/rights/public-content check | Passed | 27.72s |
| Owned CPU source inventory check | Passed | 0.13s |
| Focused source/exchange CTests, including docs contract, source identity and frontend registration | 5/5 passed | 72.54s |
| Final full public serial CTest suite | 139/140 passed; qualification_runner alone timed out | 1195.20s |

The final full-suite failure is test 96, qualification_runner, with the unchanged 300-second timeout. It printed “sh: /bin/ps: Operation not permitted”. CTest registers this test as python3.14 tests/tools/test_verify_playable.py. That test module contains no /bin/ps call; the imported tools/verify_playable.py uses /usr/bin/pgrep as its process-listing helper for live RetroArch preflight/cleanup. The caller of /bin/ps remains unidentified; no process check, timeout or acceptance rule was weakened. The final run also passed sdk_example_docs_contracts, libretro_frontend_registration, LB2 route/fresh-process controls, state exchange, public save tests, and owned CPU tests.

Earlier full-suite attempts are retained in the execution record: 135/140 in 636.46 seconds before the confirmed fixture/API repairs; then 138/140 in 1209.07 seconds, with the remaining docs failure caused by the stale native-save source identity and the qualification_runner timeout. After correcting both documented native-save identity rows and refreshing their rights provenance, sdk_example_docs_contracts and the full suite’s docs test passed. No earlier result replaces the final 139/140 result.

The current documentation gate passed after the native-save identity correction. The earlier native-save suite run completed its public save observations but exited nonzero at the final documentation check because the recorded identity was stale; the corrected identity is documented above, and the final CTest save checks passed. No RetroArch or private receipt acceptance is implied.

## Independent review

The standard execute:post review examined all 21 scoped files and found no issues. See [09-REVIEW.md](09-REVIEW.md). This clears the independent review gate; the final public-suite gate remains open because `qualification_runner` timed out with `/bin/ps: Operation not permitted`.

## Task commits

The plan ledger measures 41 implementation/evidence commits from 7d4837697f69406bad6029ab71980ae505f94d32 through dd026936a5dda3f9ac9ee5d658935b9bb0433d15:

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

## Deviations from plan

### Approved contract and test-harness corrections

- Added the README-linked guide to documentation fixtures. Positive transformed-guide tests now use a generated temporary repository with exact transformed bytes and matching rights identity; the production checker remains unchanged, and stale source digests still have a negative rejection check.
- Updated the SDK frontend source closure with the four Phase 09 inputs and the exact public provenance rows. Removed only the obsolete private-contract token expectation after confirming that the receipt-derived scene binding remains required by the validator and regression checks.
- Corrected focused stale SDK documentation expectations to the existing LB2 native-save contract. Updated the expected input mask from 0x000003ff to 0x000fffff because docs/mvs-media.md explicitly defines rejection only outside 0x000fffff; the board-I/O expectation was not changed to match observed behavior.
- Updated the illegal-opcode test from EORI.W to the still-unsupported EORI.L form, retaining fail-closed assertions. Refreshed the owned CPU source manifest through its existing procedure, including the changed test_timing.c digest.
- Updated the state-exchange assertion to require four source/target pairs per current profile, each with assertions, instead of a stale fixed total of eight pairs.
- Refreshed native-save docs to the measured current identity while preserving the prior value and evidence scope. Refreshed the first-party rights row and outer manifest digest for each affected tracked revision.
- Added an injected process-list spy to the generated no-launch validator test. Live route preflight and process checks remain unchanged.
- The installed roadmap progress updater counted any summary, including one with status halted, as completed. I restored Plan 09-04 to unchecked, Phase 09 to 3/5 complete and STATE to 17/20 plans complete while preserving the blocker, metric and session record.

These repairs changed documentation, validators, test expectations, source identities and rights metadata; they did not alter emulator behavior, relax acceptance thresholds, or add live evidence.

## Issues and remaining blockers

- The final required full public CTest command is nonzero because qualification_runner timed out. Its failure remains open and must not be called green.
- The independent implementation review is clear with no findings.
- Actual LB2 receipt acceptance, current route/audio refresh, fresh-process continuation, both SRAM policies and FRONT-04 remain owned by 09-05. This plan used only generated evidence and no live frontend or private receipt.
- Phase 09 and FRONT-04 remain incomplete. Phase 08's GUIHOLD and Phase 10's dependencies are unchanged. No requirement completion flags were changed; the host-pacing seed remains a future candidate.

## Handoff

Context can be cleared while preserving this checkout and ignored local evidence/settings. Keep the checkout and ignored settings in place. The remaining action is to resolve the qualification_runner timeout without weakening its checks, then rerun the required Wave 4 acceptance. Do not start 09-05 until Plan 09-04 is cleared. When resuming this halted plan, run only:

    $gsd-execute-phase 09 --wave 4 --ws cpu-bus-diagnostic-sdk-alpha

After the offline plan is actually complete, stop at the workflow boundary; the user decides when to resume the separate actual-acceptance work in Wave 5.

## Self-Check: PASSED

The summary file exists, its whitespace check passes, and all 41 task commits are reachable from the recorded plan base. The final metadata commit is deliberately not included in the 41 task-commit count above.
