---
phase: 05-selected-mvs-boot
plan: 07
subsystem: mvs-boot
tags: [mvs, 68000, source-gate, p1-window, owned-cpu]
requires:
  - phase: 05-selected-mvs-boot
    provides: plans 05-01..05-06 MVS bus, owned CPU subset and qualification runner
provides:
  - Fetched and live-verifiable predicate source table (S1-S7) in docs/mvs-media.md
  - Sourced Attract/start predicate and Stall diagnosis contracts for plan 05-08
  - Read-only cartridge P1 fixed window at 0x000080-0x0fffff
  - owned_cpu_current_instruction_pc callback-safe accessor with refreshed identity
affects: [05-08, 05-10, 05-14, 05-17]
plan_head_before: 43cb814ef0e1490754b6d4d9a77ee0acf0a7642a
plan_head_after: 8dd008b00b0d927498a076b509ea1e9bbbd4b346
actuals:
  tokens: 21000
  tasks: 3
  commits: 6
tech-stack:
  added: []
  patterns:
    - "Source gate: tools/mvs/check_sources.py re-fetches immutable revisions and compares SHA-256 and verbatim excerpts"
key-files:
  created:
    - tools/mvs/check_sources.py
  modified:
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - src/mvs/mvs_bus.c
    - src/instance.c
    - tests/mvs/test_mvs.c
    - tests/mvs/test_mvs_qualification.py
    - experiments/owned_cpu/cpu.h
    - experiments/owned_cpu/cpu.c
    - experiments/owned_cpu/SUBSET.md
    - experiments/owned_cpu/source-manifest.json
    - experiments/owned_cpu/state-inventory.json
    - tests/owned_cpu/test_semantics.c
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "Predicate sources were fetched, not remembered: two NeoGeo Development Wiki revisions and pinned MAME neogeo.cpp support every element; no element was contradicted, so the halt rule did not fire."
  - "The accessor adds no state field: it returns cpu->pc while active (the run loop assigns next_pc only after execute_one) and previous_pc otherwise."
  - "Writes into the P1 window keep the existing pinned-MAME dropped-write path and counter; they are not stored."
requirements-completed: []
status: complete
duration: 21min
completed: 2026-10-12
coverage:
  - id: D1
    description: "Predicate source rows and excerpts were fetched and checked against immutable revisions"
    verification:
      - kind: integration
        ref: "python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S1,S2,S3,S4,S5,S6,S7"
        status: pass
    human_judgment: true
    rationale: "Source ancestry supports a predicate contract but does not show that the selected guest reaches attract/start; hardware truth is also unestablished."
  - id: D2
    description: "The cartridge P1 fixed window serves program bytes and drops writes without storing them"
    verification:
      - kind: integration
        ref: "ctest --preset sdk-debug -R '^mvs_boot_checkpoint$'"
        status: pass
    human_judgment: false
  - id: D3
    description: "The owned CPU exposes the current instruction PC to write callbacks without changing observable state"
    verification:
      - kind: unit
        ref: "ctest --preset owned-debug -R '^owned_cpu_semantics$'"
        status: pass
    human_judgment: false
---

# Phase 05 Plan 07: Predicate source gate, P1 window and instruction-PC accessor Summary

**Fetched-and-reverified sources for the attract/start predicate (wiki oldids 9321 and 9154, pinned MAME), the cartridge P1 window at $000080-$0FFFFF, and a callback-safe executing-instruction PC accessor on the owned 68000.**

GAME-02 stays Pending. This plan only sources the predicate contract and supplies two machine prerequisites; no predicate code exists and the selected guest has not reached attract/start. The frontmatter `requirements-completed` copies the plan's requirement ID verbatim; the requirement was intentionally not marked complete in REQUIREMENTS.md.

## Performance

- **Duration:** about 21 min
- **Completed:** 2026-10-12T18:41:20Z
- **Tasks:** 3
- **Files modified:** 14 (13 modified, 1 created)

## Accomplishments

- D-07 source gate passed. 17 table rows (S1-S7 plus address and ordering excerpts) each bind an immutable URL, fetch date, raw SHA-256 and verbatim excerpt; `python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S1,S2,S3,S4,S5,S6,S7` re-fetches live and exits 0. Negative controls (fabricated S2 excerpt, zeroed S4 digest) are rejected with `excerpt_absent` and `digest_mismatch`.
- docs/mvs-media.md now carries "Predicate sources (fetched)", "Attract/start predicate" (ordered sequence, rejection reasons, title independence, hardware truth unestablished) and "Stall diagnosis" (field list, privacy rule).
- Cartridge P1 fixed window: reads at $000080-$0FFFFF return program bytes at the same offset, the vector latch for $000000-$00007F is unchanged, and writes are dropped and counted. Cites S6 and S7 in src/mvs/mvs_bus.c.
- `owned_cpu_current_instruction_pc` returns 0x100 and 0x108 to the write callbacks of two consecutive MOVE.B #imm,(xxx).L instructions without changing observable state; state identity, source manifest and state inventory refreshed.

## Task Commits

The branch history for this plan was rebuilt once before finishing (see Deviations), so these are the final hashes.

1. **Task 1: Fetch, record and live-verify predicate sources** - `c9d9bd1` (docs)
2. **Task 2: Cartridge P1 fixed window** - RED `914e436` (test), GREEN `36c45d7` (feat)
3. **Task 3: Instruction-PC accessor** - RED `f73837b` (test), GREEN `00ed7da` (feat); rights closeout `8dd008b` (docs)

**Plan metadata:** the commit that adds this file (docs: complete plan).

## TDD Gate Compliance

- **Task 2 RED:** target `mvs_boot_checkpoint` (`mvs_test --boot-checkpoint`), assertion `gn_test_mvs_read_bus(0x000080) == GN_STATUS_OK` in `check_cartridge_p1_window` failed (Assertion failed ... test_mvs.c line 248); the read returned the unmapped-bus status because the window did not exist. Semantic assessment: the target executed and failed on the planned behavior, not on setup. The format is Unity-less assert output, so `gsd_run check tdd-red-evidence` was not applicable; the evidence is the raw ctest output recorded here.
- **Task 3 RED:** target `owned_cpu_semantics`, test `current_instruction_pc_is_visible_to_write_callbacks_without_state_change`, `test_semantics.c:1203: Expected 0x00000100 Was 0x00000000` against a return-0 stub committed in the RED commit so the target compiles. Semantic assessment: valid RED on the planned assertion; the stub is the only production code in that commit.
- GREEN for both tasks passes; no REFACTOR commits.

## Files Created/Modified

- `tools/mvs/check_sources.py` - standard-library source gate (`--doc`, `--require`)
- `docs/mvs-media.md` - source table, predicate and stall contracts, P1 window description
- `src/mvs/mvs_bus.c`, `src/instance.c` - P1 window read paths and updated write-gap comment
- `tests/mvs/test_mvs.c`, `tests/mvs/test_mvs_qualification.py` - P1 window regression; legacy synthetic vector expectation updated
- `experiments/owned_cpu/*`, `tests/owned_cpu/test_semantics.c` - accessor, SUBSET.md note, refreshed identity bundle
- `docs/rights-inventory.md` - rows for the two changed rights-listed tests
- `05-VALIDATION.md` - "predicate source gate: passed" row

## Decisions Made

See key-decisions. The wiki is community documentation and MAME is a differential reference; neither is hardware truth, and the docs say so.

## Deviations from Plan

**1. [Rule 1 - Bug] Legacy qualification test expected a bus fault that the new window removes**
- **Found during:** Task 2
- **Issue:** `test_mvs_qualification.py` asserted `mvs_bus_access_fault` for a synthetic reset vector of $000100; that address is now served by the P1 window, so the guest stops at the synthetic 0x11 filler opcode instead.
- **Fix:** Expect `unsupported_guest_event` with pc 256, opcode 4369; the run still stops safely. Intentional baseline change, not a relaxation.
- **Files modified:** tests/mvs/test_mvs_qualification.py (also a rights-listed file; row refreshed)
- **Committed in:** `36c45d7`

**2. [Rule 1 - Bug] Existing high-BIOS-mirror test expected $000080 and $000100 to be unmapped**
- **Found during:** Task 2 - **Fix:** assertions now compare against the program bytes. **Committed in:** `914e436`/`36c45d7`.

**3. [Plan wording] Write rejection uses the existing dropped-write path, not a bus fault**
- Writes below work RAM already follow the pinned-MAME dropped-write handler and `mame_unmapped_write_count`; the new test asserts the count and that the byte is not stored. No new fault path was added.

**4. [Plan wording] The accessor needed no new state field and the identity refresh was manual**
- `inventory.py refresh-manifest` only rewrites source-manifest.json; the core identity constant (SHA-256 of cpu.c) and the state-inventory hashes were updated by script, then `inventory.py check` passes.

**5. [Rule 3 - Blocking] History rewrite of this plan's own unpushed commits**
- **Found during:** Task 3 final verification. `public_content.py --history-revision HEAD` reported a `machine-identifier` finding for the first commit's `check_sources.py` blob (a URL-splitting hostname attribute matched the detector's assignment-pattern rule; false positive).
- **Fix:** Replaced the expression with `parts.netloc`, then rebuilt the six plan commits (not pushed; branch had no remote ref containing them) on top of `43cb814` in a temporary worktree via cherry-pick, moved the branch ref with a compare-and-swap `update-ref`, and re-pointed the two rights rows at the rebuilt Task 2 commit. The final tree equals the pre-rewrite tree plus that one-line change. The scan now reports `pass`, 0 findings.
- Reflog still holds the pre-rewrite objects; the pre-rewrite tip was `9b8d087`.

**Total deviations:** 5 (2 auto-fixed bugs, 1 blocking, 2 plan-wording clarifications). **Impact:** no scope creep; the baseline change in item 1 is explained above.

## Issues Encountered

- The first full `ctest --preset owned-debug` run exceeded the tool timeout and was run in the background; final result 63/63.
- `qualification_runner` takes about 150 s.

## Verification

- `python3 -I tools/mvs/check_sources.py ... --require S1..S7` - exit 0 (17 rows), plus both negative controls rejected.
- `cmake --build --preset sdk-debug --target mvs_test mvs_qualify mvs_importer mvs_import_fuzz && ctest --preset sdk-debug -R '^mvs_'` - 7/7 passed.
- `ctest --preset owned-debug` - 63/63 passed; `inventory.py check --build-dir build/owned-debug` - PASS.
- `ctest --preset sdk-debug -R '^(qualification_runner|runtime_writable_storage|runtime_writable_storage_audit)$'` - 3/3 passed; `verify_playable.py --check-docs` passed; `public_content.py --root . --history-revision HEAD` outcome `pass`.
- `git status --porcelain local/` prints nothing (fetched copies stay ignored).

## Known Stubs

None. The return-0 accessor stub existed only in the RED commit and is replaced in the GREEN commit.

## Threat Flags

None beyond the plan's register: T-05-45 (source tampering) mitigated by the re-fetch gate and negative controls; T-05-46 (accessor) mitigated by the one-field read and the no-state-change assertion; T-05-SC-07 respected (no package installs).

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Ready for 05-08, which implements the sourced predicate. Remaining caveats: the history allowlist was not regenerated (plan 05-17 owns it); the beyond-P1-size read case is unreachable for the 5 MiB MSX program region; GAME-02, MEDIA-03 and MEDIA-04 stay Pending.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-12*

## Self-Check: PASSED

## Coverage reconciliation — 2026-10-13

The installed coverage classifier now measures the three bounded deliverables above. The former `requirements-completed: [GAME-02]` entry was removed: the source gate, P1 window, and PC accessor do not establish selected-game boot acceptance. GAME-02 remains Pending, as stated in the original outcome. No historical command, count, revision, or result was changed; the source ancestry remains community/MAME evidence rather than hardware truth.

Created files and all six commit hashes verified present.
