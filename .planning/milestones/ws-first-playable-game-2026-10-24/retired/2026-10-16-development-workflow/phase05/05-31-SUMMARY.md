---
phase: 05-selected-mvs-boot
plan: 31
subsystem: testing
tags: [mvs, native-qualification, source-manifest, ctest]
requires:
  - phase: 05-29
    provides: Existing bounded MVS qualification wrapper, diagnostics, and CPU inventory generator
provides:
  - Exit-aware positive qualification and durable uncertain decode-failure receipt handling
  - CMakeLists source-manifest identity refresh with an independently reviewed delta
  - Current gate and review evidence with routing halted before selected observation
affects: [05-28, 05-13, 05-14, 05-15, 05-16, 05-17, MEDIA-04, GAME-02]
actuals:
  # Diff-size calibration units (chars/4), not runtime token use; runtime use is unknown.
  tokens: 14230
  tasks: 3
  commits: 7
tech-stack:
  added: []
  patterns:
    - Positive native results require exit status zero and the existing exact result schema
    - Synthetic subprocess failures traverse launcher, main receipt path, atomic writer, and read-back
key-files:
  created:
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-31-REVIEW.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-31-SUMMARY.md
  modified:
    - tools/mvs/qualify_local_boot.py
    - tests/mvs/test_mvs_qualification.py
    - experiments/owned_cpu/source-manifest.json
    - docs/mvs-media.md
    - docs/testing.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-GAP-LEDGER.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/deferred-items.md
    - .planning/workstreams/first-playable-game/STATE.md
    - .planning/workstreams/first-playable-game/ROADMAP.md
key-decisions:
  - "Require zero native exit for attract acceptance; preserve valid exit-one native_execution_error diagnostics and progress."
  - "Keep C46/R22 and halt before C47 while mandatory self-test and aggregate gates fail."
requirements-completed: []
coverage:
  - id: P05-31-D1
    description: "Exit-aware positive acceptance and durable uncertain decoding-failure receipts on synthetic inputs"
    requirement: MEDIA-04
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug -R '^(mvs_failure_diagnostics|mvs_board_behavior|mvs_import_contract|qualification_runner)$' --output-on-failure --no-tests=error; 4/4 at the repair revision"
        status: pass
    human_judgment: false
  - id: P05-31-D2
    description: "CMake-only manifest reconciliation; required inventory self-test remains failed"
    verification:
      - kind: other
        ref: "python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug; 31 fields and 10 sources"
        status: pass
      - kind: other
        ref: "python3 tools/owned_cpu/inventory.py self-test --build-dir build/owned-debug; obsolete missing-field expectation"
        status: fail
    human_judgment: false
  - id: P05-31-D3
    description: "Required current gates and independent review; halt before selected observation"
    requirement: GAME-02
    verification:
      - kind: other
        ref: "05-31-REVIEW.md; clean repair review at b764c223533d"
        status: pass
      - kind: integration
        ref: "Owned Debug 65/66, owned ASan/UBSan 65/66 and SDK ASan/UBSan 52/53; security-register consistency failed"
        status: fail
    human_judgment: false
duration: 66m
completed: 2026-10-15
status: halted
commits: 7
plan_head_before: 7cc236495c5da51fbf70b759b1b08bc807cbb33a
plan_head_after: 14b5fce49b38b503f3e5e7557e22abdc08d465ef
---

# Phase 05 Plan 31: Native Qualification Integrity Summary

**The MVS wrapper now rejects misleading positive exits and preserves uncertain decode failures; C46/R22 remains the last recorded observation.**

## Performance

- **Duration:** 66 minutes
- **Started:** 2026-10-15T09:15:12-04:00 (immutable plan-entry capture)
- **Stopped:** 2026-10-15T10:21:00-04:00
- **Tasks:** 3 executed; Task 1 passed, while Tasks 2 and 3 halted at required pre-existing gates
- **Files modified:** 13, including this summary and final state/roadmap updates

## Accomplishments

- Added two registered test-first regressions and corrected both wrapper defects. Positive `attract_start` now requires exit status zero; valid exit-one `native_execution_error` retains bounded diagnostics and progress. Actual post-launch Unicode decoding failures now produce a durable sanitized uncertain receipt.
- Refreshed only the generated `CMakeLists.txt` source-manifest record. The 38-path closure and CPU, state, timing, and historical acceptance evidence remain byte-identical. The current rights row binds the committed test blob and source revision.
- Ran the current-source gate matrix and same-run independent review. The review is clean with zero findings. Three aggregate gates and the inventory self-test remain failed on unrelated pre-existing consistency defects, so execution halted before any selected launcher call.

## Task Commits

1. **Task 1 RED: wrapper boundary regressions** — `b194b35` (test)
2. **Task 1 GREEN: truthful native qualification outcomes** — `f3b48b1` (feat)
3. **Task 2: generated CPU source identity** — `663ac23` (chore)
4. **Task 3: committed test-source rights binding** — `7cb7bf3` (fix)
5. **Task 3: current gate and halt evidence** — `a351df4` (docs)
6. **Task 3: bind G3 result to gate record** — `b764c22` (docs)
7. **Task 3: same-run independent review disposition** — `14b5fce` (docs)

The required final metadata commit is separate from the measured seven plan commits.
The `actuals.tokens` figure measures diff-size calibration units (characters divided by four), not model token consumption. Runtime token use is unknown.

## Verification and Review

The two new positive-suite tests recorded expected RED results before implementation; `gsd_run check tdd-red-evidence` accepted both evidence records. The focused task suite passed 4/4 at the Task 1 revision. The configured positive importer suite now contains 38 tests; failure diagnostics contains 8 and mutation controls contain 23.

| Required check | Result |
|---|---|
| Owned CPU inventory check | Pass: 31 fields, 10 sources, no mutable globals or callback-owner mutation |
| Owned CPU inventory self-test | **Fail:** removes `bus_cycles`, then expects obsolete `reset_signal_events`; later mutation controls are not reached |
| Owned Debug | **65/66:** only `planning_security_register_consistency` fails |
| SDK Debug / MVS / Z80 / storage | **18/18** selected CTests pass; SDK matrix/evidence pass with 28 cases and 62 assertions; qualifier freshness passes |
| MVS and Z80 source checks | Pass |
| Owned ASan/UBSan | **65/66:** same security-register failure |
| SDK ASan/UBSan | **52/53:** same security-register failure |
| SDK MVS/Z80 TSan | **16/16**, no skipped tests or unsupported signal |
| Current rights and public-content checks | Pass; all 48 rights rows validate |
| Strict G3 after review evidence commit | Pass: 179 segment-3 commits, 196 media digests, 49 media names, 0 guest PCs |

The unchanged `05-SECURITY.md` declares 28 open threats while 27 rows satisfy `block_on`; it is outside this plan's six owned repair paths. Full gate logs and the zero-file private archive-capture result remain in ignored local qualification evidence. The independent review at source revision `b764c223533ddb5467551486f4cddb6c497ad9fc` verified the immutable entry and snapshots, pre-first-repair timing, source/test path inventory, exact rights binding, manifest delta, and preserved history. It found zero critical, warning, or informational findings. See [05-31-REVIEW.md](./05-31-REVIEW.md).

## TDD Gate Compliance

- **RED:** Both new tests failed for their intended defects before implementation, with exit-zero and normal-receipt controls retained. Expected failure output remains in ignored local evidence.
- **GREEN:** The wrapper changes pass the focused 4/4 CTest slice and preserve both zero-progress and completed-progress exit-one diagnostics.
- **Plan acceptance:** Task 2's mandatory inventory self-test and Task 3's required aggregate gates did not pass. These are not waived by focused test results.

## Issues Encountered

The inventory self-test has a stale expected missing-field name, and the unchanged security register's count differs from the number of qualifying open rows. Both files are outside Plan 05-31's ownership. The failures are preserved in `deferred-items.md`; no unrelated code or security register was changed. No C47 attempt, selected-media invocation, or observation replay occurred. The last shared row remains C46/R22, and both original archive causes remain UNKNOWN.

## Routing and Next Step

**Routing: halt.** Phase 05, MEDIA-04, and GAME-02 remain incomplete. Plans 05-28 and 05-13..17 stay held; no selected acceptance outcome is inferred from diagnostics or source checks. The concrete next discriminator is a separately authorized gap plan assigning owners for the security-register count and the inventory self-test expectation, then rerunning every required gate and obtaining a fresh review before considering C47.

Suggested next command: `$gsd-plan-phase 05 --gaps --ws first-playable-game`.

## Self-Check: PASSED

---
*Phase: 05-selected-mvs-boot*
*Plan: 31; status: halted*
