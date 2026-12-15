---
phase: 13-neo-bomberman-playable-route
plan: "03"
subsystem: emulation-harness
tags: [neo-bomberman, replay, first-fault-ledger, rights-inventory, fixture-identity, ctest]
dependency_graph:
  requires:
    - phase: 13-neo-bomberman-playable-route
      plan: "02"
      provides: bounded Neo Bomberman driver, 1801-mask schedule and HEAD-built observation core
    - phase: 13-neo-bomberman-playable-route
      plan: "01"
      provides: ORI.L and PC-indexed OR route blockers cleared, native first-fault ledger
  provides:
    - parse_first_fault_line and record_replay_fault plus the record-fault subcommand
    - expanded 56-test driver suite including a mocked passing run receipt
    - full 1801-mask deterministic replay receipt at schedule-end with no fault
    - rebound root CMakeLists fixture identities and rights inventory rows
    - disposable smoke intermediates removed
  affects: [13-neo-bomberman-playable-route, 14-generalized-cpu-board-coverage]

actuals:
  tokens: 8378
  tasks: 2
  commits: 3
  plan_head_before: 58f7fb5448097e4447e49f6292f7d3d03abda3ed
  plan_head_after: e23b390d3cff502655d38b93ccfcd6501b6cbd91

tech-stack:
  added: []
  patterns:
    - bounded marker/field parsing of the core first-fault line into native failure tokens
    - idempotent ledger creation plus append that preserves unrelated ledger keys
    - rights cascade ordering: fixture rebind commit, then inventory rebind referencing it

key-files:
  created: []
  modified:
    - tools/mvs/qualify_local_neobomberman.py
    - tests/mvs/test_qualify_local_neobomberman.py
    - tests/fixture/rights-manifest.json
    - docs/rights-inventory.md

key-decisions:
  - "Parse only the marker and the six ledger fields; map numeric component/stage/reason codes to the same tokens native_failure emits and reject NONE/unknown codes."
  - "The full 1801-mask replay reached schedule-end with no fault, so no bounded CPU/board fix-forward was needed and the 13-01 ledger stands unchanged."
  - "Rebind the two root CMakeLists fixture rows to the 13-02 commit that introduced the final bytes, then rebind the inventory in a follow-up commit including the manifest self-row."
  - "Remove the disposable smoke schedule/replay intermediates after retaining the full replay receipt and path-free summary."

patterns-established:
  - "Replay first fault: parse the receipt fault_line into component/stage/reason/pc/opcode/active_frames, append with source replay and a fault-line digest."
  - "Rights cascade: fixture rebind first, then inventory rebind whose manifest self-row cites the fixture-rebind commit."

requirements-completed: []

coverage:
  - id: D1
    description: "The expanded driver suite covers manifest/readiness/session/refusal/receipt/predicate/schedule/ledger contracts, including fault-line parsing and a mocked passing run receipt, without launching a frontend."
    requirement: PLAY-04
    verification:
      - kind: unit
        ref: "python3 tests/mvs/test_qualify_local_neobomberman.py (56 tests)"
        status: pass
      - kind: integration
        ref: "ctest -R '^mvs_qualify_local_neobomberman$'"
        status: pass
    human_judgment: false
  - id: D2
    description: "The current observation Release core replays the full 1801-mask schedule over the generic bundle to schedule-end with frames_requested/frames_executed 1801 and a null fault_line."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "tools/mvs/replay_route.py replay --schedule build/phase13/neobombe-schedule.json -> build/phase13/neobombe-replay.json"
        status: pass
    human_judgment: false
  - id: D3
    description: "The replay summary is path-free and carries the core, content, schedule and final-state hashes."
    requirement: PLAY-04
    verification:
      - kind: integration
        ref: "python3 -I assertions over build/phase13/neobombe-replay-summary.json"
        status: pass
    human_judgment: false
  - id: D4
    description: "The new test row, the rebound ORACLE row and the rebound fixture manifest self-row match committed bytes and ancestor revisions; public-content and fixture-identity gates pass."
    requirement: PLAY-04
    verification:
      - kind: other
        ref: "public_content.validate_repository_inventory() and verify_playable.fixture_source_identity_errors(..., 'HEAD')"
        status: pass
    human_judgment: false
  - id: D5
    description: "The Last Resort driver and its rights rows are unchanged and the disposable smoke intermediates are removed."
    requirement: PLAY-04
    verification:
      - kind: other
        ref: "git diff --exit-code HEAD -- tools/mvs/qualify_local_lastresort.py; HEAD-row comparison; smoke-file absence check"
        status: pass
    human_judgment: false

# Metrics
duration: ~25min
completed: 2026-12-14
status: complete
---

# Phase 13 Plan 03: Full Replay, First-Fault Ledger and Rights Rebind Summary

Added the replay first-fault ledger parser, expanded the Neo Bomberman driver suite to 56 tests, replayed the full 1801-mask schedule to a path-free `schedule-end` receipt with no fault over the HEAD-built observation core, and rebound the rights inventory and fixture identities to the committed bytes.

## Performance

- **Duration:** ~25 min
- **Started:** 2026-12-14 (session)
- **Completed:** 2026-12-14
- **Tasks:** 2
- **Files modified:** 4
- **Commits:** 3 (measured `git rev-list --count 58f7fb54..HEAD`)

## Accomplishments

- Added `parse_first_fault_line(line, active_frames)` to the driver: it finds the `MVS first fault:` marker behind any frontend prefix, parses `valid`/`component`/`stage`/`reason`/`pc_valid`/`pc`/`opcode_valid`/`opcode`, maps the numeric codes to the native `main_cpu`/`sound_cpu`/`board`/`internal`, `observe`/`irq_update`/`execute`/`bus_access`/`sound_catchup`/`watchdog_reset`/`timing_accounting` and `internal_failure`/`bus_failure`/`cycle_limit`/`invalid_state`/`clock_overflow`/`accounting_mismatch` tokens, and fails closed on a missing marker/field, `valid=0`, unknown codes or a malformed hex coordinate.
- Added `record_replay_fault(replay_path, ledger_path)` and the `record-fault` subcommand: it requires a `fault` stop with a non-empty `fault_line`, appends the six-field site plus `source: replay` and `fault_line_sha256`, creates the ledger with a `sites` list when absent, preserves unrelated keys and writes path-free.
- Expanded `tests/mvs/test_qualify_local_neobomberman.py` from 42 to 56 tests: fault-line parsing (valid/prefix/invalid pc-opcode/numeric mapping/malformed), ledger create/append/refusal/subcommand round trips, a mocked passing run receipt, and a prepare no-launch assertion.
- Ran the full 1801-mask replay against `build/local-frontend-observations-release/glueyneo_libretro.dylib` and `build/phase11/neobombe.gnmv`: `stop_reason=schedule-end`, `frames_requested`/`frames_executed` 1801, `fault_line=null`, and a 64-hex `final_state_sha256`.
- Wrote the path-free `build/phase13/neobombe-replay-summary.json` with core/content/schedule/final-state hashes and no absolute paths.
- Rebound both root `CMakeLists.txt` rows in `tests/fixture/rights-manifest.json` to the 13-02 committed digest/byte count/revision, then rebound the inventory: added the affirmative MIT row for the new test, rebound the `tests/owned_cpu/ORACLE.md` row to its 13-01 bytes, and rebound the manifest self-row to the fixture-rebind commit.
- Confirmed the Last Resort driver and its rights rows are byte-identical to HEAD and removed the disposable `smoke-schedule.json`/`smoke-replay.json` intermediates.

## Task Commits

1. **Task 13-03-01: Parse replay first faults and expand driver tests** — `d55fdfcd` (feat)
2. **Task 13-03-02a: Rebind root CMakeLists fixture identities** — `7ec1d06c` (chore)
3. **Task 13-03-02b: Register Neo Bomberman tests and rebind rights rows** — `e23b390d` (docs)

The full replay and rights gates produced ignored `build/phase13/` output only; no additional tracked commit was needed for those verification steps.

## Files Created/Modified

- `tools/mvs/qualify_local_neobomberman.py` — `parse_first_fault_line`, `record_replay_fault`, `record-fault` subcommand and bounded JSON reader.
- `tests/mvs/test_qualify_local_neobomberman.py` — 14 new tests (56 total) covering parsing, ledger round trips, the mocked passing run path and prepare no-launch.
- `tests/fixture/rights-manifest.json` — both root CMakeLists rows rebound to digest `c04042eb…`, 94370 bytes, revision `3e081e9c`.
- `docs/rights-inventory.md` — new test row, rebound ORACLE row (`a05c3df9…`, 273813 bytes, `2c97be7c`) and rebound manifest self-row (`a86a44f3…`, 60713 bytes, `7ec1d06c`).

Private ignored evidence (not tracked, not committed): `build/phase13/neobombe-replay.json`, `build/phase13/neobombe-replay-summary.json`, `build/phase13/neobombe-schedule.json`, `build/phase13/neobombe-plan.json`, `build/phase13/first-fault-ledger.json` and the 13-01 native receipts.

## Decisions Made

- No bounded fix-forward was required: the full replay reached `schedule-end` with no fault, so the 13-01 first-fault ledger and the owned CPU/board runtime are unchanged by this plan.
- Parsing requires `valid=1` and a known non-NONE component/stage/reason code; a `valid=0` or unknown-code line is rejected rather than recorded as a site.
- The fixture rebind and inventory rebind are separate commits so the manifest self-row can cite the fixture-rebind commit and the new manifest digest, per the rights cascade.

## First-Fault Ledger (Phase 14 input)

The full replay produced `fault_line: null`, so this plan appended nothing to `build/phase13/first-fault-ledger.json`. The ledger still carries the two 13-01 native sites, both fixed:

| Component | Stage | Reason | PC | Opcode | Active frames | Decoded form | Fixed here |
|-----------|-------|--------|----|--------|---------------|--------------|------------|
| main_cpu | execute | internal_failure | 8738 (0x2222) | 129 (0x0081) | 432 | ORI.L #imm,D1 | yes, 13-01-01 |
| main_cpu | execute | internal_failure | 75884 (0x1286c) | 33915 (0x847b) | 1446 | OR.W (d8,PC,Xn),D2 | yes, 13-01-02 |

No replay site remains open from this plan.

## Deviations from Plan

None - plan executed as written. The replay required no bounded fix-forward, so the conditional CPU/board changes were not needed.

## Known Stubs

None.

## Threat Flags

None beyond the plan's threat register. T-13-10 (fault-line tampering) is covered by bounded marker/field parsing with fail-closed rejection and unit regressions. T-13-11 (receipt disclosure) is covered by a path-free summary asserted against absolute-path patterns. T-13-12 (rights/fixture tampering) is covered by committed digests, byte counts and ancestor revisions enforced by `validate_repository_inventory` and `fixture_source_identity_errors`. T-13-SC: no packages were added.

## Next Phase Readiness

- The offline proof is complete: the generic bundle replays the full 1801-mask schedule to a clean deterministic receipt over the HEAD-built observation core.
- The rights and fixture cascades match the committed bytes; the new test is registered in CTest and the inventory.
- Plan 13-04's actual foreground RetroArch run remains gated on a fresh user confirmation that the Mac is unlocked and available.
- `PLAY-04` stays Pending until the actual RetroArch route and phase verification, matching the Phase 12 `PLAY-03` precedent.

## Self-Check: PASSED

- Created files verified: `build/phase13/neobombe-replay.json`, `build/phase13/neobombe-replay-summary.json` (ignored).
- Commits verified: `d55fdfcd`, `7ec1d06c`, `e23b390d` are ancestors of HEAD.
- Unit suite (56 tests), the full replay, `public_content.validate_repository_inventory()`, `verify_playable.fixture_source_identity_errors(..., "HEAD")` and the `mvs_qualify_local_neobomberman` CTest all pass.
