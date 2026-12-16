---
phase: 05-selected-mvs-boot
plan: 10
subsystem: mvs-board
tags: [mvs, vblank, interrupt-timing, irq-acknowledge, handoff, owned-cpu]
requires:
  - phase: 05-selected-mvs-boot
    provides: plan 05-08 stall diagnosis and demanded-behavior list, 05-07 sourced predicate contract
provides:
  - Per-instance raster clock and VBlank interrupt produced only from executed 68000 clocks (src/instance.c)
  - Level-sensitive IRQ line with $3C000C acknowledge, applied at instruction boundaries
  - interrupts_taken diagnosis counter that works with the owned CPU's real entry charge
  - CTest mvs_board_behavior (irq-timing group) with five wrong-behavior controls
  - Source rows S8-S17 and the Interrupts and timing / Cartridge program windows contract sections
  - One recorded selected rerun and a handoff of the true first blocker to plan 05-11
affects: [05-11, 05-12, 05-13, 05-17]
plan_head_before: 879e7a9395494e5b63eebbf7e98d34ab521d76e2
plan_head_after: 92a99341817cfaaff4a12e655b71722613cef848
actuals:
  tokens: 10600
  tasks: 3
  commits: 4
tech-stack:
  added: []
  patterns:
    - "Clock-derived board events: gn_run_mvs advances a per-instance frame position by executed clocks and fast-forwards a stopped CPU only up to the next event"
    - "Case-group dispatcher: mvs_test --board-behavior selects groups inside test_mvs.c so later plans add groups without CMake or evidence-list changes"
key-files:
  created: []
  modified:
    - src/instance.c
    - tests/mvs/test_mvs.c
    - CMakeLists.txt
    - tools/verify_sdk.py
    - tests/sdk/test_matrix_evidence.py
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
key-decisions:
  - "VBlank is implemented as the plan names it, but the selected rerun is byte-identical to 05-08: the guest never lowers the interrupt mask, so the inferred timing demand is recorded as unconfirmed."
  - "The first blocking signal is an owned-CPU decode defect (MOVE.L An,(d16,An) executed as MOVEA.L An,An), which is a handoff to plan 05-11, not an edit here."
  - "Banked P2 window, LSPC line counter, timer interrupt and power-on IRQ3 are not implemented: no recorded run demanded them. Their sources are pinned for the first run that does."
  - "interrupts_taken no longer assumes a 44-clock entry charge; it keys on an exception-only step that leaves an autovector 25-31."
requirements-completed: [GAME-02]
coverage:
  - id: D1
    description: "VBlank interrupt raised at the cited clock from emulated time, acknowledged through $3C000C, and visible as guest-taken interrupts"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "ctest --preset sdk-debug -R '^mvs_board_behavior$' (mvs_test --board-behavior, check_irq_timing)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Wrong-behavior controls bite: mask 7, no acknowledge, wrong acknowledge bit, reset restarts the frame phase, independent interleaved instances"
    requirement: GAME-02
    verification:
      - kind: unit
        ref: "mvs_test --board-behavior; mutation runs shifting the IRQ clock, removing the acknowledge, narrowing it to bit 0 and not resetting the frame position each failed an assertion"
        status: pass
    human_judgment: false
  - id: D3
    description: "Source-cited constants (rows S8-S17) reproduce live, with fabricated-excerpt and zeroed-digest controls rejected"
    requirement: GAME-02
    verification:
      - kind: other
        ref: "python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S1,S2,S3,S4,S5,S6,S7,S8,S9,S10,S11,S12,S13,S14,S15,S16,S17"
        status: pass
    human_judgment: false
  - id: D4
    description: "Sanitizer, SDK matrix, evidence suite and public-content history gate at the plan's final commit"
    requirement: GAME-02
    verification:
      - kind: integration
        ref: "ctest --preset sdk-asan-ubsan -R '^mvs_'; python3 tools/verify_sdk.py --suite matrix; python3 tools/verify_sdk.py --suite evidence; python3 -I tools/public_content.py --root . --history-revision HEAD"
        status: pass
    human_judgment: false
  - id: D5
    description: "Selected guest progress past the timing dependency"
    requirement: GAME-02
    verification: []
    human_judgment: true
    rationale: "The selected media is private and cannot run in public CI; the recorded rerun shows no progress and a different blocker (owned-CPU decode, plan 05-11). The rerun and the scratch diagnosis are local, counts-only evidence."
duration: about 35min (start time was not recorded at execution start)
completed: 2026-10-12
status: complete
---

# Phase 05 Plan 10: Board timing, VBlank interrupt and demand-gated banking Summary

**VBlank interrupts now come from per-instance emulated clocks with a level-sensitive $3C000C acknowledge and five wrong-behavior controls, but the selected run is unchanged: its real blocker is an owned-CPU decode defect (a `MOVE.L An,(d16,An)` store executed as `MOVEA.L An,An`) that restarts the BIOS about ten times, so the loop ended in a handoff to plan 05-11.**

GAME-02 stays Pending. `requirements-completed` copies the plan's requirement ID verbatim; REQUIREMENTS.md was intentionally not updated.

## Performance

- **Duration:** about 35 min (start time not recorded at the start of execution)
- **Completed:** 2026-10-12T20:01Z (SUMMARY write)
- **Tasks:** 3 (Task 2 closed with no behavior added; see below)
- **Files modified:** 8 (0 created)

## Accomplishments

- `src/instance.c`: `mvs_frame_cycle` and `mvs_frame_count` advance by executed clocks only (768 clocks per line, 264 lines, VBlank flip-flop at line 240 plus 29 clocks, so the first IRQ is at clock 184,349). Pending bits use the $3C000C acknowledge layout; the highest pending source (IRQ3 3, raster 2, VBlank 1) is applied with `owned_cpu_set_irq` at each instruction boundary. A stopped CPU that cannot take a pending level idles in one step bounded by the watchdog, the budget and the next VBlank clock. The "no IRQ producers" comment is replaced by pinned-source line citations.
- `interrupts_taken` could never fire (it required a 44-clock charge while the owned CPU charges 72); it now keys on an exception-only step that leaves vector 25-31.
- `mvs_test --board-behavior` / CTest `mvs_board_behavior`: exact boundary (no entry at clock 184,348, none at 184,349, one after), four entries in four frames, mask-7 control, never-acknowledge and wrong-bit-acknowledge storms, reset restarts the frame phase, and three interleaved instances with different slice sizes stay independent. Registered in `CTEST_CASES["mvs"]` and the evidence test (9 MVS tests).
- `docs/mvs-media.md`: "Interrupts and timing" (each constant with source rows and evidence class), "Cartridge program windows" (mapping in force and its divergence from MAME's initial bank base), claim-table rows, and source rows S8-S17 (reproduced live, 46 rows).
- `05-VALIDATION.md`: dated rerun row, classification of the first blocking event, Task 2 and Task 3 closeouts.

## Task Commits

1. **Task 1 (tracer): guest-taken VBlank from emulated time, end to end** - `9dbb5a3` (feat)
2. **Task 2: demand-gated banking, line counter, timer interrupt** - `aa315b8` (docs; nothing demanded, loop stopped at the 05-11 handoff)
3. **Task 3: rights row** - `300bcbb` (docs, rights-inventory alone); **closeout record** - `92a9934` (docs)

**Plan metadata:** the commit that adds this file.

## Selected rerun (public values only)

One `python3 tools/mvs/qualify_local_boot.py` run after the VBlank change: `guest_instruction_budget_exhausted`, 256/256 chunks, 32,255,007 instructions, `interrupts_taken` 0, `irq_ack_writes` 10, all at SR mask 7 and in the BIOS region, REG_VRAMRW 1,012,774 reads and REG_DIPSW 29, `attract_rejection` `TRACE_OVERFLOW` (read first; no USER-entry event precedes it). It is identical to 05-08.

**Handoff, not a repair here.** A scratch driver (uncommitted, counts and encoding classes only) shows the BIOS restarting every ~25.7 million cycles through its illegal-instruction vector; the preceding instruction is a `MOVE.L An,(d16,An)` that the owned CPU matches against a mask that ignores the destination mode (`experiments/owned_cpu/cpu.c`), executes as `MOVEA.L An,An`, overwrites A5 and desynchronizes the PC. With that one mask corrected in a throwaway edit (reverted; `experiments/` is clean) the run stops at the first unsupported-opcode fault on exactly that encoding after 649,473 watchdog pets. The file is not declared by this plan; owner is 05-11, row type `handoff`. A scratch read counter found 0 reads in `$200000-$2FFFFF` over the same run.

## Decisions Made

- Keep VBlank although the rerun did not need it: the plan names it, pinned MAME and the wiki fix it, and regressions cover it. It is recorded as an unconfirmed inferred demand (T-05-31).
- Do not implement the banked window, line counter, timer interrupt or power-on IRQ3: nothing demanded them; their rows S11/S12b/S16/S17 are pinned. The linear `$200000` mapping stays and its divergence (MAME's initial base is the second megabyte for programs over one megabyte) is documented.
- Restart the frame phase at load and `gn_reset` rather than mimic MAME's free-running screen on a warm reset; unobserved by the selected run and stated in the doc.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] `interrupts_taken` could never count an interrupt**
- **Found during:** Task 1 (first board-behavior run showed the plumbing was untested end to end, as 05-08 had flagged)
- **Issue:** the check required an exception-cycle delta of exactly 44, but the owned CPU charges 72 for an autovector entry.
- **Fix:** count an exception-only step (no completed instruction, exception cycles increased) that leaves vector 25-31.
- **Files modified:** `src/instance.c`, `docs/mvs-media.md`
- **Verification:** `mvs_board_behavior` asserts 1, 4 and per-instance counts
- **Committed in:** `9dbb5a3`

**2. [Rule 1 - Bug] Fast-forward of a stopped CPU was disabled by any non-zero IRQ level**
- **Found during:** Task 1 design (a pending masked VBlank would have made STOP loops advance one clock per host iteration)
- **Fix:** fast-forward whenever no pending level is acceptable at the current mask, bounded by the next VBlank clock.
- **Files modified:** `src/instance.c`
- **Committed in:** `9dbb5a3`

**3. [Rule 1 - Bug] USER-entry note could fire for a step that takes an interrupt instead**
- **Fix:** the note is skipped when an acceptable interrupt is pending.
- **Files modified:** `src/instance.c`
- **Committed in:** `9dbb5a3`

**4. [Plan wording] Task 2 produced no new behavior**
- The behaviors were all "only if demanded"; none was, so Task 2 is a recorded stop with a handoff. No RED/GREEN commits exist for it (no behavior-adding task, so the TDD gate does not apply).

**5. [Plan wording] Rights row scope**
- Only `tests/mvs/test_mvs.c` has a row among this plan's files; `docs/rights-inventory.md` was committed alone as required.

**Total deviations:** 3 auto-fixed bugs, 2 plan-wording clarifications. **Impact:** none on scope; no undeclared file was edited.

## Issues Encountered

- **Owned-CPU decode defect (needs plan 05-11).** Described above. The mask contradicts the fail-closed rule in `docs/mvs-media.md` ("neighboring MOVE.L An,Dn remains unsupported"; "Other unsupported encodings remain fail-closed").
- **Interrupt-entry charge disagreement (finding for 05-11).** `experiments/owned_cpu` SUBSET cites Table 7-15 for 72 clocks while `tests/owned_cpu/ORACLE.md` lists 44 from Table 8-14. This plan made its counter independent of the number; the CPU was not changed. The manual tables were not re-fetched here.
- **Overflow rule unchanged.** `TRACE_OVERFLOW` after the restarts is a consequence of the stall; the contract in `docs/mvs-media.md` was not altered.
- The public-content history gate, which failed in 05-08 on a committed 05-07 summary blob, reports outcome pass at the final commit of this plan.

## Verification

- `ctest --preset sdk-debug -R '^mvs_'` - 9 of 9; `ctest --preset sdk-asan-ubsan -R '^mvs_'` - 9 of 9, no sanitizer output.
- Mutation controls (each failed an assertion, then restored): IRQ clock shifted by one, acknowledge removed, acknowledge narrowed to bit 0, frame position not reset.
- `python3 tests/sdk/test_matrix_evidence.py` passed; `verify_sdk.py --suite matrix` pass (1,440 assertions, 45 cases, 10 lanes); `--suite evidence` pass (18 cases).
- `ctest --preset sdk-debug -R '^(qualification_runner|runtime_writable_storage|runtime_writable_storage_audit)$'` 3 of 3; `verify_playable.py --check-docs` passed.
- `check_sources.py --require S1..S17`: 46 rows live; fabricated excerpt -> `excerpt_absent`, zeroed digest -> `digest_mismatch`.
- `python3 -I tools/public_content.py --root . --history-revision HEAD` - outcome pass at `92a9934`.
- Acceptance greps: no "no IRQ producers" text in `src/instance.c`; `MAX_RUN_CHUNKS 256u` matches in `tools/mvs/mvs_qualify.c`.

## Known Stubs

None. The unmodeled raster and IRQ3 producers are documented as not implemented (their pending bits exist in the mask with no producer) and are not wired to any UI.

## Threat Flags

None beyond the plan's register. T-05-31: the added behavior has pinned sources, a regression and wrong-behavior controls, no PC special case, bound unchanged; its demand is recorded as unconfirmed. T-05-32: the never-acknowledge storm is covered and bounded by the cycle budget; sanitizer lane clean. T-05-33: rows carry register names, encoding classes and counts only; the history scan passes. T-05-SC-10: no package installs.

## User Setup Required

None.

## Next Phase Readiness

Next plan: `05-11` (unsupported 68000 encodings). Run `/gsd-execute-phase 05 --ws first-playable-game` after the user continues. 05-11 must first correct the over-wide `MOVEA.L An,An` mask in `experiments/owned_cpu/cpu.c`, then implement the real `MOVE.L An,(d16,An)` encoding with a manual timing citation, and rerun the qualifier, reading `attract_rejection` first. It should also settle the 44-versus-72 interrupt-entry charge. The VBlank source is ready for the first run that lowers the mask. GAME-02, MEDIA-03 and MEDIA-04 stay Pending; phase 05 is not complete.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-12*

## Self-Check: PASSED

Modified files verified present; commits `9dbb5a3`, `aa315b8`, `300bcbb`, `92a9934` verified as ancestors of HEAD; the `tests/mvs/test_mvs.c` rights row carries sha256 `0fdaa87b...` matching the committed blob; `mvs_board_behavior` is in `CTEST_CASES["mvs"]`.
