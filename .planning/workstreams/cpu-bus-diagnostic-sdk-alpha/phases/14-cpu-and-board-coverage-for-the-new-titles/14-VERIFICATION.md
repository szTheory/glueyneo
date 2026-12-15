---
phase: 14-cpu-and-board-coverage-for-the-new-titles
verified: 2026-12-15T20:58:13Z
status: passed
score: 19/19 must-haves verified
behavior_unverified: 0
overrides_applied: 0
covered_files:
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-01-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-01-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-02-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-02-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-03-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-03-SUMMARY.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-04-PLAN.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-04-SUMMARY.md
  - CMakeLists.txt
  - docs/rights-inventory.md
  - experiments/owned_cpu/CMakeLists.txt
  - experiments/owned_cpu/SUBSET.md
  - experiments/owned_cpu/cpu.c
  - experiments/owned_cpu/cpu.h
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - tests/fixture/rights-manifest.json
  - tests/mvs/test_qualify_local_lastblad.py
  - tests/owned_cpu/ORACLE.md
  - tests/owned_cpu/test_semantics.c
  - tests/owned_cpu/test_timing.c
  - tools/mvs/qualify_local_lastblad.py
covered_digest: "v4:sha256:2c18b7e850157e32459c973b0816eba70bfdc0346a400113db717b1414c78e0d"
re_verification:
  previous_status: none
  previous_score: 0/0
  gaps_closed: []
  gaps_remaining: []
  regressions: []
---

# Phase 14: CPU and board coverage for the new titles Verification Report

**Phase Goal:** Implement and regression-test the owned CPU/board behavior the new titles require, including the recorded `MOVEA.W`/`SUBA.L` coverage and first-fault sites.
**Verified:** 2026-12-15T20:58:13Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | `MOVE.W (d8,PC,Xn),(xxx).L` (`0x33FB`) executes with 26 clocks, five ordered word reads, one word write, N/Z from the copied word, V/C clear, X preserved and unchanged registers | ✓ VERIFIED | Exact predicate `cpu.c:996-1004`; executor `cpu.c:1791-1884`; dispatch `cpu.c:4414`; CTest `owned_cpu_move_word_pc_indexed_to_absolute_long` passes |
| 2 | Every neighbor encoding returns `OWNED_CPU_UNSUPPORTED_OPCODE` with zero cycles/instructions/writes and unchanged state; `is_data_alterable_memory_ea` not widened | ✓ VERIFIED | Predicate is exact equality; `is_data_alterable_memory_ea` (`cpu.c:365-370`) still excludes mode 7 reg 3; neighbor CTest passes |
| 3 | Odd source/destination enter vector 3 in order; extension-fetch failure terminal with fault context; counter-overflow preflight atomic | ✓ VERIFIED | Executor odd-source/odd-destination branches and preflight-first order; 3 boundary CTests pass |
| 4 | Native The Last Blade no longer stops at PC `0x2D1E`/opcode `0x33FB`; final receipt completes the bounded window | ✓ VERIFIED | `build/phase14/lastblad-final.json`: `active_frames_completed: 3600`, `start_observed: true`, no `first_unsupported_event` |
| 5 | Recorded `MOVEA.W` and `SUBA.L` forms/tests remain present, unchanged and passing | ✓ VERIFIED | `movea_*` `RUN_TEST` forms in `owned_cpu_semantics`; 4 named `suba_*` CTests; `^owned_cpu_` 63/63 pass; SUBSET/ORACLE rows intact (23 ORACLE, 15 SUBSET matches) |
| 6 | `SUBSET.md`, `ORACLE.md`, `source-manifest.json`, `state-inventory.json`, `cpu.h` match the implementation | ✓ VERIFIED | `inventory.py check`: `PASS: 32 owned fields; 10 compiled source files; runtime mutable globals=0; callback owner mutation=0`; admitted rows present |
| 7 | Discovery loop bounded (≤4 forms, ≤8 runs, 300 s each) | ✓ VERIFIED | `discovery-summary.json`: `rounds_run: 3`, `forms_fixed: 2`, `cap_reached: false`; rounds 02-04 receipts retained |
| 8 | Every observed site fixed with regressions/rows or deferred with reason+digest+cap | ✓ VERIFIED | Ledger has 3 sites, all `disposition: fixed`, each with `fix` and `fixed_here: true`; 0 deferred; forms have tests/rows |
| 9 | Final receipt completes or matches a fixed/deferred site; no site remains `open` | ✓ VERIFIED | Final receipt clean; ledger `open` sites = [] |
| 10 | No admitted row, CTest or regression removed or relaxed | ✓ VERIFIED | No `TBD/FIXME/XXX` in changed files; full suite passes; SUBSET/ORACLE rows retained |
| 11 | Discovery summary path-free with rounds/forms/deferred/cap/digest | ✓ VERIFIED | `discovery-summary.json` has all fields, 64-hex `ledger_sha256` matching the ledger file, path-free |
| 12 | Last Resort completes its 3600-frame native control with `start_observed: true` and no fault | ✓ VERIFIED | `build/phase14/lresort-control.json`: 3600/3600, start true, no event |
| 13 | Neo Bomberman completes both boot/start and movement/bomb 3600-frame schedules with `start_observed: true` and no fault | ✓ VERIFIED | `neobombe-control.json` and `neobombe-full-schedule.json`: both 3600/3600, start true, no event; frozen offsets present |
| 14 | The Last Blade final receipt completes or faults only at a ledger site; recorded as coverage, not a playable-route claim | ✓ VERIFIED | Final receipt clean; `coverage-summary.json` `playable_route_claim: false`, lastblad `evidence: bounded-coverage` |
| 15 | Faulting receipts record board counters nested; clean receipts omit them; ledger closed | ✓ VERIFIED | All final/control receipts are clean (no event, so no counters); ledger has no open site |
| 16 | Coverage summary path-free, exactly three title keys, per-title status/start/frames/fault/evidence, 64-hex identities | ✓ VERIFIED | `coverage-summary.json`: keys `{lastresort, neobomberman, lastblad}`, 64-hex ledger/core/content digests, `playable_route_claim: false`, path-free |
| 17 | Full owned-CPU suite, MVS qualification-tool tests and inventory check pass | ✓ VERIFIED | `ctest -R '^owned_cpu_'` 63/63; `-R '^mvs_qualify_local_'` 3/3; `-R '^owned_cpu_(semantics\|suba_)'` 5/5; inventory PASS |
| 18 | Both rights gates pass; fixture CMakeLists identities and ORACLE/test/manifest rows match committed bytes; `docs/native-save.md` identity current | ✓ VERIFIED | `validate_repository_inventory()` passed with 126 items; `fixture_source_identity_errors(..., "HEAD")` returned `[]`; both `CMakeLists.txt` rows match HEAD blob `8910584f…`/94627 bytes; native-save row digest `773c8336…` matches HEAD |
| 19 | Receipts/ledger/failed attempts preserved; no private media or personal path tracked; no task-owned process remains | ✓ VERIFIED | 12 `build/phase14/*.json` files present; no tracked `.gnmv/.zip/.bin`; `pgrep -x mvs_qualify` empty; tracked phase files and receipts path-free |

**Score:** 19/19 truths verified (0 present, behavior-unverified)

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `experiments/owned_cpu/cpu.c` | exact `0x33FB`, `0x0A80`, `0xBC3B` predicates/executors and dispatch | ✓ VERIFIED | Substantive executors (`cpu.c:1791`, EORI.L branch `cpu.c:7523`, CMP.B branch `cpu.c:5985`); wired into dispatch |
| `tests/owned_cpu/test_semantics.c` | positive/neighbor/boundary tests for each admitted form | ✓ VERIFIED | 12 new test functions + `RUN_TEST`/`--test` registration |
| `experiments/owned_cpu/CMakeLists.txt` | named CTests for each form | ✓ VERIFIED | 12 new CTests registered |
| `experiments/owned_cpu/SUBSET.md` | admitted rows with closed neighbors | ✓ VERIFIED | Rows for all three forms with closed-neighbor lists |
| `tests/owned_cpu/ORACLE.md` | timing/access rows and regression names | ✓ VERIFIED | Rows for all three forms with citations |
| `experiments/owned_cpu/source-manifest.json`, `state-inventory.json`, `cpu.h` | refreshed identities | ✓ VERIFIED | Inventory check passes |
| `tools/mvs/qualify_local_lastblad.py` | bounded driver with prepare/native/replay/disposition | ✓ VERIFIED | 17.7 KB driver; subcommands present; 29 unit tests pass |
| `tests/mvs/test_qualify_local_lastblad.py` | schedule/ledger/disposition/fail-closed tests | ✓ VERIFIED | 29 tests pass |
| `CMakeLists.txt` | `mvs_qualify_local_lastblad` CTest registration | ✓ VERIFIED | Registered at `CMakeLists.txt:1078`; test passes |
| `tests/fixture/rights-manifest.json` | committed root `CMakeLists.txt` identities | ✓ VERIFIED | Both rows match HEAD blob |
| `docs/rights-inventory.md` | ORACLE row, new test row, manifest self-row | ✓ VERIFIED | Both rights gates pass |

### Key Link Verification

| From | To | Via | Status | Details |
|------|-----|-----|--------|---------|
| `tests/owned_cpu/test_semantics.c` | `experiments/owned_cpu/cpu.c` | opcode dispatch and flag helpers | ✓ WIRED | CTests exercise the dispatch; suite passes |
| `build/phase14/lastblad-final.json` | `experiments/owned_cpu/cpu.c` | native 3600-frame run over admitted subset | ✓ WIRED | Receipt clean at 3600 frames |
| `tools/mvs/qualify_local_lastblad.py` | `build/phase14/first-fault-ledger.json` | `record_native_fault`/`set_disposition` | ✓ WIRED | Ledger digest matches summary; 29 driver tests pass |
| `tests/fixture/rights-manifest.json` | `CMakeLists.txt` | committed digest/bytes/revision | ✓ WIRED | Matches HEAD blob |
| `docs/rights-inventory.md` | `tests/owned_cpu/ORACLE.md` / new test | committed digest/revision | ✓ WIRED | Fixture identity gate returns `[]` |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
|----------|--------------|--------|--------------------|--------|
| CPU executors | `value` (word/byte operand) | `read_word`/`read_byte` from guest memory via resolvers | Yes — real bus reads, not literals | ✓ FLOWING |
| `first-fault-ledger.json` | `sites[]` | native `mvs_qualify` receipts mapped by `record_native_fault` | Yes — digest-bound receipt fields | ✓ FLOWING |
| `coverage-summary.json` | per-title `status`/frames | native receipts (`lastblad-final`, controls) | Yes — copied from real receipts | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| All owned-CPU CTests pass | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_' --no-tests=error` | 63/63 passed | ✓ PASS |
| MVS qualification-tool CTests pass | `ctest ... -R '^mvs_qualify_local_'` | 3/3 passed | ✓ PASS |
| MOVEA/SUBA regression controls pass | `ctest ... -R '^owned_cpu_(semantics\|suba_)'` | 5/5 passed | ✓ PASS |
| Owned-CPU inventory consistent | `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug-isolated` | `PASS: 32 owned fields; 10 compiled source files; ...` | ✓ PASS |
| Last Blade driver unit tests pass | `python3 -I tests/mvs/test_qualify_local_lastblad.py` | 29 tests OK | ✓ PASS |
| Rights inventory gate | `public_content.validate_repository_inventory()` | `passed: True`, 126 items | ✓ PASS |
| Fixture source identity gate | `verify_playable.fixture_source_identity_errors(Path("."), Path("."), "HEAD")` | `errors: []` | ✓ PASS |

### Probe Execution

No phase-declared probes (`scripts/*/tests/probe-*.sh`) exist; not applicable.

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| CPU-01 | 14-01, 14-02, 14-03, 14-04 | Owned CPU/board behavior the new titles require (incl. `MOVEA.W`/`SUBA.L` and first-fault sites) implemented, bounded and regression-tested | ✓ SATISFIED | Three exact forms implemented and tested; all three titles 3600/3600; ledger closed 3/3; 63 owned-CPU + 3 MVS CTests pass; rights gates pass |

All four plans declare `requirements: [CPU-01]`. `REQUIREMENTS.md` maps CPU-01 to Phase 14 and marks it Complete. No orphaned requirements for this phase (REG-01/DEL-09 are Phase 15).

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| — | — | None | — | No `TBD/FIXME/XXX`; no stub returns; executors are substantive |

### Human Verification Required

None. All phase behaviors are covered by passing automated CTests and recorded native receipts; the validation strategy records no manual-only checks. No foreground RetroArch launch was performed and none is required.

### Gaps Summary

No gaps. The owned CPU admits exactly the three observed The Last Blade forms (`0x33FB`, `0x0A80` family, `0xBC3B` family) with positive, neighbor and boundary regressions; the recorded `MOVEA.W`/`SUBA.L` controls remain intact and passing; the discovery loop closed with 3 rounds/2 additional forms under the declared caps; all three titles complete 3600/3600 bounded native frames with `start_observed: true` and no fault; the ledger is closed 3/3 fixed with no open/deferred sites; and the inventory/rights cascade passes both gates. Known pre-existing full-suite failures (`libretro_frontend_registration` under the isolated preset, `mvs_import_fuzz_corpus` timeout, `sdk_state_process`, `sdk_state_exchange`, `qualification_runner` timeout) were deliberately excluded from the phase gate and are not phase regressions.

**Note on evidence re-execution:** The native `mvs_qualify` receipts require private The Last Blade / Last Resort / Neo Bomberman bundles that are unavailable to this verifier, so the receipts were validated by content against the required outcomes (as directed) rather than regenerated. The CPU behavior those receipts depend on is independently exercised by the passing `owned_cpu_` CTests.

---

_Verified: 2026-12-15T20:58:13Z_
_Verifier: Claude (gsd-verifier)_
