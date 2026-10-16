---
phase: 05-selected-mvs-boot
plan: 25
subsystem: mvs-demand-loop
tags: [mvs, owned-68000, TDD, recovery, reg-status-b, r20]
status: stopped-replan-required
requires:
  - phase: 05-selected-mvs-boot
    provides: 05-24 loop prerequisites and C20 entry from the 05-22 R23 stop
provides:
  - Five source-qualified owned-68000 forms and the observed REG_STATUS_B high-byte read
  - Six counted segment-3a reruns with C preserved from 20 to 26
  - R20 stop naming the existing MVS save-RAM negative control; attempted RED withdrawn
  - Self-review, current debug/sanitizer evidence and an unexplained initial archive-test failure retained for review
affects: [05-26, 05-27, 05-28, GAME-02]
plan_head_before: d2c9166969c98cabad54060c2984d6d984ae75f7
plan_head_after: 646c7636ffee18ebdb37d2088eb8659d5f6bb909
commits: 26
actuals:
  tokens: 18185
  tasks: 3
  commits: 26
tech-stack:
  added: []
  patterns: [demand-first-RED-GREEN-record, explicit-cumulative-counter, source-qualified-register-lane]
key-files:
  created: [.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-25-SUMMARY.md]
  modified: [experiments/owned_cpu/cpu.c, experiments/owned_cpu/cpu.h, experiments/owned_cpu/source-manifest.json, experiments/owned_cpu/state-inventory.json, tests/owned_cpu/test_semantics.c, src/instance.c, tests/mvs/test_mvs.c, docs/mvs-media.md, .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md]
key-decisions:
  - "Recover the existing post-SUBQ report once at C21; no duplicate qualification run or segment-start row."
  - "REG_STATUS_B serves only the observed high-byte lane with released inputs and absent card, under pinned MAME differential evidence."
  - "R20 forbids relocating the existing MVS negative control under this plan's CPU-only control-move exception; withdraw output-3 work and retain C26."
  - "Carry the original archive-test failure as unexplained even though isolated, diagnostic and fresh complete runs passed."
requirements-completed: []
coverage:
  - id: D1
    description: Five demanded CPU forms with result, CCR, timing, bus and neighboring-form evidence
    requirement: GAME-02
    verification:
      - kind: unit
        ref: tests/owned_cpu/test_semantics.c and owned-debug 65/65
        status: pass
      - kind: integration
        ref: owned-asan-ubsan current run 65/65 and inventory.py check
        status: pass
    human_judgment: false
  - id: D2
    description: REG_STATUS_B high byte with mirrors, reset, isolation and fault controls
    requirement: GAME-02
    verification:
      - kind: integration
        ref: mvs_test --board-behavior and sdk-debug MVS/Z80/storage 17/17
        status: pass
      - kind: other
        ref: check_sources.py 103 rows and sdk-asan-ubsan 51/51
        status: pass
    human_judgment: false
  - id: D3
    description: Selected guest reaches attract/start
    requirement: GAME-02
    verification: []
    human_judgment: true
    rationale: "Not achieved. R20 stops at system-latch output 3; GAME-02 remains Pending. No independent review or selected frontend qualification is claimed."
duration: 113min
completed: 2026-10-13
---

# Phase 05 Plan 25: Demand Loop Segment 3a Summary

**Five observed CPU forms and the system-status high byte advanced the selected guest through six counted reruns, then the plan stopped at R20 with C26 and the next latch write unimplemented.**

## Performance

- Started: 2026-10-13T17:29:17Z; completed: 2026-10-13T19:23:15Z.
- Elapsed: 113 minutes, including the interrupted executor and recovery boundary.
- Tasks: 3; files changed before summary: 9; task commits: 26.
- Actual token estimate: realized plan diff characters divided by four, not a harness token count.

## Accomplishments

- Recovered the existing post-SUBQ report newer than its GREEN commit, checked freshness and recorded row 20 at C21 without rerunning. The one uncounted segment-start row remains at C20 with bound C50.
- Admitted `SUBQ.L #n,Dn`, `CMP.B (xxx).L,Dn`, `CLR.W (xxx).L`, `PEA (d16,PC)` and `MOVE.B #imm,(d16,An)` with primary PRM and UM Rev. 9.1 Section 8 citations, failing-first regressions, bus accounting and unsupported-neighbor controls. Closeout adds all SUBQ quick/register combinations and CLR neighbor state checks.
- Admitted only REG_STATUS_B's high-byte read at the observed register, with released inputs and absent card. S23-S23i pin the MAME source ancestry; the low-byte and word lanes remain unsupported.
- Recorded rows 20-25 with cumulative C21-C26, each observing a different next first blocking demand. Row 25 first demands system-latch output 3. Its attempted RED was reverted and the uncommitted implementation/private getter discarded because an existing save-RAM control expects that write to fail. The last row is `stop after 25 (R20, no run)`, C26.
- Completed the self-review and current verification batch. The first sanitizer invocation's archive-test failure remains an explicit unknown; no test or gate was relaxed. Independent review remains open at 05-26.

## Task Commits

| Boundary/item | RED | GREEN | Record |
|---|---|---|---|
| Precondition / segment start | — | — | `17260f7`, `333c091` |
| 20 SUBQ.L | `b9a684e` | `30a105f` | `fe1011d` (recovered report) |
| 21 CMP.B absolute long | `36ce70b` | `f053305` | `3212e58` |
| 22 CLR.W absolute long | `c901636` | `2f0dd94` | `7c4a9dc` |
| 23 PEA PC displacement | `b99f1bc` | `4b1ed2e` | `ade9d9b` |
| 24 MOVE.B immediate displacement | `03d0442` | `ea3d2bf` | `7d8bc74` |
| 25 REG_STATUS_B high byte | `c75c26f` | `54894b4` | `89c1015` |
| 26 output 3 attempt | `3537aa2` | none | RED reverted by `6aed8dd`; sources `ed8b8c6`; R20 stop `7b8ee1f` |
| Closeout | coverage/fixture corrections `2c59470` | no runtime change | self-review/sanitizers `646c763` |

## Decisions and Evidence Limits

The counter was never reset or rebased; this segment spent six counted runs and its single uncounted start, with no resume-confirmation run. The initial report was recorded, not repeated. Every accepted report had qualifier_build=fresh and passed the freshness check. No selected run followed the output-3 attempt or the closeout test changes.

PEA tests check the existing push helper's word order and the chosen address-error preflight; manual timing/semantics do not establish physical word-write order or fault restart behavior. REG_STATUS_B is reference-emulator differential evidence, not hardware truth. Sound handshake and audible output were not added. ORACLE/SUBSET/rights transcription remains 05-28's responsibility.

## Deviations from Plan

1. **[Rule 3 — recovery] Incomplete executor return.** Four prior commits existed without a summary. After explicit user continuation, the parent resumed inline at B20 from the report newer than GREEN. No completed work was replayed.
2. **[Rule 3 — test harness] CLR host-fault observation assumption.** The new test incorrectly expected observation success after a host fault. The local RED was corrected to the existing fault contract and re-proven against pre-implementation source before GREEN committed.
3. **[Rule 3 — test harness] Output-3 RED initially committed before a compile error was noticed.** The new test used a nonexistent observation field. The local RED was corrected/amended and its intended write-assertion failure was classifier-verified before implementation. That whole RED was later reverted for R20.
4. **[Stop table R20] Existing MVS control expectation.** `wrong_saveram_latch_output` in tests/mvs/test_mvs.c writes output 3 and expects GN_STATUS_CPU_FAILURE. Admitting that write turns the expectation into success; the allowed CPU control moves do not cover this MVS control. No runtime change from the attempt remains, and the stop adds no count.

The valid RED runs used complete Unity-to-TAP or compiled-C-to-unittest adapters. Each returned RED_EVIDENCE_OK, with semantic inspection confirming the planned unsupported-encoding or register-write/read assertion; raw reports remain local. Invalid harness attempts were not treated as behavior evidence.

## Verification and Open Outcomes

- owned-debug: 65/65; sdk-debug MVS/Z80/storage: 17/17, including all nine MVS tests.
- Current owned-asan-ubsan: 65/65; sdk-asan-ubsan: 51/51, excluding only the documented runtime_writable_storage failure. No ASan/UBSan runtime diagnostic.
- SDK qualification/storage checks: 3/3; SDK matrix: pass; owned inventory: pass; source checker: 103 rows; counter C26/bound35; control check: 361 timing assertions, 39 neighbor tables; freshness and G3: pass.
- TSan: not required because the Z80 sound handshake was not linked into the runtime.
- **25-SR-06 remains open:** the initial owned sanitizer invocation passed 64/65, failing the pre-existing receipt/archive test because a clone archive was rejected as incomplete before its expected forged-inventory rejection. The unchanged test passed in isolation, a clone probe matched all 661 entries/types, an instrumented full qualification run passed 170/170 with zero incomplete-archive events, and the full sanitizer confirmation passed. Root cause is unknown; the original failure is retained for 05-26. No exclusion, assertion, budget or gate changed.
- **open: independent reviewer (05-26 checkpoint).** Self-review does not close this finding.

## User Setup Required

None.

## Next Phase Readiness

05-25's three tasks are executed to the plan's allowed R20 endpoint; Phase 05 is incomplete and GAME-02 stays Pending. 05-26 must review the loop code before further gap work. The R20 control needs explicit scope in a subsequent gap plan; 05-27 cannot resume its counted share from this row and 05-13's guest-handoff precondition is not met. Nothing was pushed or published.

## Self-Check: PASSED

All 26 task commits are reachable on the current branch. The summary exists, the counter and control gates passed, and the validation section preserves the last R20 row and the original unexplained test failure.
