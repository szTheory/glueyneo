---
phase: 06-retroarch-continuation-and-save-policies
plan: "05"
subsystem: testing
tags: [libretro, retroarch, frontend-continuation, provenance, SRAM]

requires:
  - phase: "06-03"
    provides: actual frontend save/load path, RASTATE MEM extraction, and observed native witness
  - phase: "06-04"
    provides: measured SRAM policy, undo, writeback, restart, and periodic-save routes
provides:
  - Source-bound local selected-scene frontend continuation route
  - Fail-closed recurring public frontend suite and exact CTest membership controls
  - Current frontend/save contract and Phase 06 provenance checks
affects: [phase-06-boundary-review, phase-07-rights-inventory]

actuals:
  tokens: 28539
  tasks: 3
  commits: 6
plan_head_before: d744ba95ecd99e8baad695f82bf6331b632ca5cf
plan_head_after: 9570caea4d9cabe33e9ca21defd070368a165733
commits: 6

tech-stack:
  added: []
  patterns:
    - Existing CTest/Python registration and verification paths reused for the frontend suite
    - Phase-specific source and fixture provenance checked against current file bytes
key-files:
  created:
    - docs/frontend-continuation.md
  modified:
    - .github/workflows/ci.yml
    - CMakeLists.txt
    - docs/first-playable-build.md
    - docs/native-save.md
    - docs/native-state.md
    - docs/testing.md
    - tests/fixture/rights-manifest.json
    - tests/libretro/retroarch_smoke.py
    - tests/libretro/test_frontend_registration.py
    - tests/libretro/test_frontend_replay.py
    - tests/libretro/test_retroarch_smoke.py
    - tools/mvs/frontend_replay.py
    - tools/verify_sdk.py
key-decisions:
  - "Keep actual private-scene evidence local and source-bound, separate from public fixtures and CI."
  - "Keep GNST, RASTATE, raw SAVE_RAM, and GNSV as distinct formats and claims."
  - "Leave FRONT-01, FRONT-02, and FRONT-03 open until phase-level review, security, validation, and goal reconciliation."
patterns-established:
  - "The recurring frontend suite requires all nine named CTest targets and fails closed on missing or empty registrations."
  - "Current documentation and provenance are checked with positive assertions and mutation controls."
requirements-completed: []

coverage:
  - id: D1
    description: "The selected private MVS scene resumes through the pinned frontend state path and matches the independent native witness."
    verification:
      - kind: e2e
        ref: "tests/libretro/retroarch_smoke.py --continuation-route private-state; exact private identities retained only in the ignored local report"
        status: pass
    human_judgment: false
  - id: D2
    description: "The public frontend regression suite runs fail-closed through the existing verification and CI paths."
    verification:
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite frontend; 9 CTest cases, 15 registration tests, 14 export tests"
        status: pass
    human_judgment: false
  - id: D3
    description: "The owning frontend/save contracts and Phase 06 source provenance match measured behavior."
    verification:
      - kind: unit
        ref: "test_frontend_registration.py --mode docs and --mode provenance"
        status: pass
    human_judgment: false

duration: 53min
completed: 2026-10-27
status: complete
---

# Phase 06 Plan 05: Private Continuation, Recurring Checks, and Provenance Summary

The selected local MVS scene now has a source-bound actual frontend continuation route, the public frontend checks run through the existing fail-closed suite, and the current frontend/save contracts are tied to measured source and frontend identities.

## Performance

- **Duration:** 53 minutes
- **Started:** 2026-10-27 19:07:51 America/New_York (first plan task commit)
- **Completed:** 2026-10-27 20:00:03 America/New_York (Task 3 commit)
- **Tasks:** 3 of 3
- **Files changed:** 14
- **Plan commits:** 6, measured from the persisted plan ledger before this summary and metadata closeout
- **Diff estimate:** 114,157 changed diff characters / 4 = 28,539 tokens; the plan estimate was 39,000 tokens

## Accomplishments

- Added and ran the existing selected private MVS scene through RetroArch's actual save, advance, and load path, then compared the restored native payload and future observed behavior against a fresh native witness. Private content, local configuration, captures, and their identities remain outside Git and public CI.
- Added the recurring `--suite frontend` route, exact nine-target CTest membership checks, registration/omission mutations, source/prohibition controls, and an existing Linux Clang CI lane. No dependency or native export was added.
- Published the current frontend continuation contract and refreshed only the Phase 06 provenance section. The release-wide Phase 07 rights inventory remains open, and Phase 04/05 results retain their separate historical labels.

## Task Commits

1. **Task 1: Resume the existing private scene through an actual frontend saved payload** — `eaff4ce4` (RED), `c045d480` (implementation).
2. **Task 2: Wire recurring frontend coverage and exact membership into existing verification** — `b2118c17` (RED), `e0a0e499` (implementation).
3. **Task 3: Publish source-bound frontend semantics and phase provenance** — `a3e67a82` (RED), `9570caea` (implementation).

## Verification

- `python3 tools/verify_sdk.py --suite frontend` — PASS, 30.047 seconds critical path: 9/9 CTest cases, 15 registration tests / 106 assertions, 14 public export tests, 120 total assertions. The run used macOS arm64, AppleClang 21.0.0.21000101, CMake 4.4.3, Ninja 1.13.2, Debug, and frontend source identity SHA-256 `2d37692b9616f4d53502b329ef0f20cb4336d40e0d1bc3e357a2fe90a72f8766`. It ran against the exact source bytes later committed as `9570caea`.
- `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs` — PASS, 5 documents, 10 mutation controls, 76 assertions.
- `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode provenance` — PASS, 13 source files, 7 mutation controls, 32 assertions.
- `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode registration` — PASS, 15 tests / 106 assertions.
- `python3 tests/consumers/test_exports.py` — PASS, 14 tests; public exports remain unchanged.
- The private route passed using RetroArch 1.22.2, upstream revision `69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576`, and executable SHA-256 `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65`. The route's exact private content/core/config identities remain in its ignored local report. This is local macOS arm64 evidence only.
- `git diff --check` passed. A bounded scan of the 14 changed files found no personal absolute paths or private email addresses.

## TDD Gate Compliance

All three tasks have separate RED and implementation commits. Task 3's docs and provenance RED evidence records both passed the installed `tdd-red-evidence` check. The final suite and focused docs/provenance checks passed after the implementation.

## Prohibition Enforcement and Limits

- Private content, states, captures, and local reports stay outside Git/public CI. The private result is not replaced by public fixture evidence, and no private content hash is included here.
- The recurring suite rejects missing, renamed, empty, stale, or misclassified required test evidence. It uses existing CTest/Python/CMake machinery and adds no dependency or generic test framework.
- GNST native state, the outer RASTATE container, raw SAVE_RAM, and GNSV durable-save envelopes are documented separately. Historical SRAM restore and preserve-current SRAM hybrid behavior remain distinct. Undo Load State and Undo Save State are not conflated.
- Emitted core callback values are distinguished from display-compositor output, audio device queues, and frontend replay position. This plan makes no physical hardware, device-output, game-save, crash-atomicity, or broader platform claim.
- The private control loop had an initial NameError during development. The implementation now retains sanitized failure function/line frames and a validated symbol name in its private report. Static/focused diagnosis was used before the final source-bound scene run; that initial failure remains local evidence and is not replaced by a relaxed acceptance condition.
- The selected local route is accepted only for the measured input, loaded image, frontend, and host identities. Linux CI integration was wired but no remote CI result is claimed here.
- Plan 06-05 is execution-complete. Phase 06 is not accepted by this summary: required phase-level review, security, Nyquist/validation, and goal-backward reconciliation remain with the orchestrator. FRONT-01, FRONT-02, and FRONT-03 remain open until that reconciliation. Phase 07's global rights inventory debt is unchanged.

## Decisions Made

- Keep actual private-scene evidence in an ignored local report, with only the software/frontend source identity and bounded result in the public contract.
- Keep all frontend/native state and save format boundaries in one owning contract linked from the existing native and testing documents.
- Record plan-level evidence without marking the phase's three requirements complete.

## Deviations from Plan

No scope or architecture deviations. The in-scope private control-loop NameError was corrected during Task 1 and included in its implementation commit; no native API or acceptance criteria changed.

## Issues Encountered

The first private route development attempt exposed a control-loop NameError. It was diagnosed with focused/static evidence, corrected, and followed by a passing actual selected-scene route. An earlier zero-complete-payload observation was kept narrow as a frontend polling/chunking/flush timing result; it was not treated as proof that paused LOAD_STATE is unsupported. No unresolved plan-task blocker remains.

## Next Phase Readiness

Plan 06-05 is complete, while Phase 06 remains pending the orchestrator-owned review, security, validation, and goal-backward gates. The active workstream should remain at the Phase 06 boundary until those gates reconcile the still-open FRONT-01/02/03 requirements. No Phase 07 work was started.

---
*Phase: 06-retroarch-continuation-and-save-policies*
*Plan completed: 2026-10-27*

## Phase-boundary security repair

Independent security review found that private-state CLI stdout retained
serializable private identifiers despite path/raw-byte checks. Repair
`5a986979` projects only constant mode/validated status in every real-main
branch while preserving full owner-only reports. Seven synthetic red cases
were captured, then pass independently after repair. The current smoke suite
runs 232 tests with one existing skip; the frontend suite, docs and provenance
checks pass. Only reporting, tests, its contract note and three phase-specific
fingerprints changed; no native/controller/persistence behavior or private
scene replay was needed. The initial finding and focused closure remain in
`06-SECURITY.md` and its history. This is an additional gate repair, outside
the original six-task-commit accounting above.

## Self-Check: PASSED

The summary exists and all six task commits are ancestors of the current branch head.
