---
phase: 05-selected-mvs-boot
plan: 27
subsystem: testing
tags: [mvs, qualification, verification, recovery, privacy]
requires:
  - phase: 05-selected-mvs-boot
    provides: Completed 05-29 recovery route and actual R20/C26 stop
provides:
  - Completed bounded demand loop from C27 through the exact C45 R20 no-run stop
  - Static immediate BTST-to-data-register support with cited semantics and timing
  - Sanitizer-backed self-review and recorded row-to-commit crosswalk
affects: [selected-mvs-boot, game-02, qualification]
actuals:
  tokens: 35450
  tasks: 3
  commits: 79
plan_head_before: 9ad6858aacd65bfabbe0cae556f95c651ede0b6f
plan_head_after: 553b31001c0ccfcde0277d63d0a58ded285ef48f
tech-stack:
  added: []
  patterns:
    - Preserve the cumulative guest-run counter and bind each observed row to its actual report and commits.
key-files:
  created: []
  modified:
    - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-SUMMARY.md
    - .planning/workstreams/first-playable-game/STATE.md
    - .planning/workstreams/first-playable-game/ROADMAP.md
key-decisions:
  - Preserve C through C45 and stop without a new run when the demanded sound handshake requires an undeclared Z80 claim-boundary file.
  - Keep pinned MAME mappings as emulator-source differential evidence; do not claim hardware or selected-game acceptance.
patterns-established: []
requirements-completed: []
coverage:
  - id: D1
    description: Bounded CPU and MVS demand loop recorded fresh observations from C27 through C45 and stopped at the named sound-command ownership boundary.
    requirement: GAME-02
    verification:
      - kind: unit
        ref: tests/owned_cpu/test_semantics.c and tests/owned_cpu/test_timing.c
        status: pass
      - kind: integration
        ref: 05-VALIDATION.md#Plan-05-27-in-plan-review
        status: pass
    human_judgment: true
    rationale: The R20 stop leaves the sound handshake and selected-game acceptance open; automated checks do not establish board behavior or full-game compatibility.
duration: 359min
completed: 2026-10-14
status: complete
---

# Phase 05 Plan 27: Bounded selected-MVS demand loop

**Owned CPU and MVS demands advanced through C45, ending at the exact sound-command R20 boundary.**

### Earlier blocked continuation (superseded historical receipt)

The first fresh Pattern C attempt stopped before C27 when the then-current G3
predicate classified a temporary archive-diagnostic suffix as a private root.
That attempt made no task source change and no guest run. Its original report and
halt outcome remain historical evidence. The exact source disposition was later
reviewed and corrected before the counted C27 confirmation; the full G3 gate
then passed. The following subsections preserve the earlier receipt verbatim
as provenance, not as the final plan outcome.

### Earlier blocked continuation — Performance

- **Duration:** about 7 minutes
- **Started:** 2026-10-14T13:15:26Z
- **Completed:** 2026-10-14
- **Tasks:** 0 of 3
- **Plan source/evidence files changed:** 0

### Earlier blocked continuation — Accomplishments

- Reconfirmed the original plan head and recovery-preparation commit as ancestors; E4 still records the actual R20/C26 output-3 stop.
- Confirmed 05-29 routes to continue with a clean independent review, the native phase index selects 05-27 as the sole ready plan, and branch-local evaluation scope resolves.
- Ran the full G3 gate with its pinned commit and exact-path checks. It failed with one `private-root` finding attributed to existing commit `63c1d2c217887c35de68f847ed0db59de6c6250e` (`fix: capture bounded archive mismatch diagnostics`). The scan covered 70 segment-3 commits, 120 media digests, 30 media names and zero guest-PC candidates. The matching path and raw output remain in the private evidence sink and are omitted here.
- Stopped immediately after that failure. No source edit, build, CTest, fresh qualification check or counted guest run was performed. C remains 26; `MAX_RUN_CHUNKS 256u` and the shared rerun table are unchanged.

### Earlier blocked continuation — Task State and Commits

- **Task 1:** Incomplete. Entry and recovery prerequisites passed; the required full G3 gate failed before source changes and C27.
- **Task 2:** Not started.
- **Task 3:** Not started.
- **Task commits:** None in this continuation. The prior recovery-preparation commit `567a7329355e688dcbe13e30bccb105be711d45a` remains in history. The measured plan ledger spans 7 commits from the original plan head through the gate-failure revision; it does not mean 7 tasks were completed.
- **Metadata closeout:** The executor's sandboxed GSD SDK call returned `staging_failed` because Git could not create its index lock. The index rolled back empty; the executor used no raw Git fallback. The orchestrator handles the authorized documentation commit through the native GSD SDK with escalated Git-write access; the final Git record owns its outcome. No task implementation commit was created.

### Earlier blocked continuation — Verification Results

| Gate | Result |
|---|---|
| Original plan head and preparation ancestry; E4/R20/C26; 05-29 route and review | Passed |
| Native phase-plan-index readiness for 05-27 | Passed |
| Branch-local 05-27 evaluation scope | Passed; 3 plan-scoped commits, including the preparation commit |
| Full G3 content/privacy gate | **Failed:** one `private-root` finding, attributed to `63c1d2c` |
| Owned Debug and SDK Debug build/test/inventory gates | Not run after the G3 failure |
| Fresh qualifier identity and counter/control gates | Not run |
| C27 resume confirmation | Not run; no new count or row |

This privacy finding does not establish either original archive-completeness cause. Both original archive causes and historical 25-SR-06 remain **UNKNOWN**. The immutable historical halt is unchanged.

### Earlier blocked continuation — Decisions Made

- Preserve the actual stop at C26 and do not continue through a failed G3 gate.
- Leave the existing finding for disposition by its owning scope; do not edit files outside this plan’s declared set or rerun the gate to seek a different result.

### Earlier blocked continuation — Deviations from Plan

None. Execution stopped at the required Task 1 gate as instructed; the remaining tasks were not attempted.

### Earlier blocked continuation — Issues Encountered

The full G3 run exited non-zero on one `private-root` finding in the existing scoped history. Its raw report is retained privately outside Git. Read-only predicate attribution found a generic temporary-filename suffix in archive diagnostic code, with no specific runtime-root or bare-username match. This narrows the next investigation; it does not disposition or bypass G3. No matching path, identity, media digest, archive/member name or guest PC is copied into tracked artifacts.

### Earlier blocked continuation — Next Phase Readiness

Plan 05-27 remains blocked and incomplete; Phase 05 and GAME-02 remain open. At this execution halt, the next workflow was focused G3 debug using the retained failure and read-only attribution. The dated debug disposition below supersedes that routing instruction; it does not change this execution outcome.

Focused G3 debug disposition (2026-10-14): the exact historical-source classification defect is corrected and the amended full gate passed with actual local private inputs. This canonical receipt still records the failed execution at blocked 0/3; its Task 1 and all subsequent gates remain uncompleted. Next workflow: fresh Pattern C execution of `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`, reading [05-27-RESUME.md](05-27-RESUME.md), at every required Task 1 gate before C27. The first counted observation remains C27; do not reset C or replay the historical stop. Both original archive causes remain independently UNKNOWN.

---
*Phase: 05-selected-mvs-boot*
*Updated: 2026-10-14*

### Earlier blocked continuation — Self-Check: PASSED

The original blocked summary existed and its recovery-preparation commit remained an ancestor. That attempt's acceptance was blocked by the then-current G3 finding; this record is superseded by the completed continuation below.

## Current continuation — Pattern C completion

### Performance

- **Duration:** 359 minutes measured from the first recorded task commit to the final verification record; continuation gaps are included.
- **Started:** 2026-10-14T11:11:25-04:00 (first task commit; dispatch start was not separately captured).
- **Completed:** 2026-10-14T17:10:19-04:00.
- **Tasks:** 3 of 3.
- **Plan files modified:** 11 (10 implementation/evidence files and this summary; native state and roadmap are execution closeout).

### Accomplishments

- Preserved the cumulative counter and recorded 19 counted observations from C27 through C45. C27 was the resume confirmation; 18 subsequent rows recorded demanded behavior. The final C45 report names the MVS sound-command byte write as the next demand. The committed `stop after 43 (R20, no run)` row leaves C at 45 and forbids another run in this plan.
- Added exact CPU support and test coverage for the observed 68000 operations through `BTST #imm,Dn`. BTST is restricted to static immediate bit tests on data registers, uses a modulo-32 bit number, changes only Z, and accounts for 10 cycles with two reads and no writes. Sources are the M68000 PRM BTST p. 4-60 and MC68000 User's Manual Rev. 9.1 Table 8-4, printed p. 8-4.
- Added pinned MAME source rows for the TEST input and sound command/reply/NMI mappings. Those rows establish emulator-source behavior and differential evidence only; they do not establish board truth.
- Owned ASan/UBSan passed 65/65. SDK ASan/UBSan passed 51/51 with only the documented `runtime_writable_storage` instrumentation-symbol case excluded. Rebuilt SDK Debug closeout tests passed 3/3; the SDK matrix passed 45 cases and 1,440 assertions across 10 lanes. The rerun-section privacy scan and final G3 scan passed.
- The sound command remains a planned ownership boundary: serving it requires declaring and updating `tests/chips/Z80-ADMISSION.md`. No Z80 runtime integration or sound reply was added.

### Task commit crosswalk

The table maps the committed row contents to the actual RED, GREEN, and row-record commits. Extra control/fixture commits are listed alongside their row. Commit subjects were not rewritten to make the history appear more uniform.

| Counter / table row | RED and control commits | GREEN commit | Row record |
|---|---|---|---|
| C27 / resume confirmation | — | — | `cfb0a6f` |
| C28 / row 26 | `dfb7ae9` | `7f989b7` | `d47c06e` |
| C29 / row 27 | `999f3dd` | `608f6e2` | `e606278` |
| C30 / row 28 | `d25af9e`, `df79e6a` control | `723d30d` | `17e5fb4` |
| C31 / row 29 | `4247149`, `4406f07` RED-fixture correction | `b7466e6` | `698d76d` |
| C32 / row 30 | `0ef12be` | `1080c60` | `b9fd18a` |
| C33 / row 31 | `2571df5` | `740c852` | `17880ca` |
| C34 / row 32 | `6cc73cb` | `2bf8e07` | `a5bee4d` |
| C35 / row 33 | `70adb4d` | `f69a574` | `0518836` |
| C36 / row 34 | `6faf831` | `af2e591` | `4a72d86` |
| C37 / row 35 | `b2ac18f`, `6bcffb2` neighbor-control correction | `51ac8ca` | `d9bfa10` |
| C38 / row 36 | `6384dad` | `b5c436c` | `5efb8d0` |
| C39 / row 37 | `c43e42c`, `c26ce80` and `40fa775` neighbor-control/cardinality fixes | `3562726` | `987abb8` |
| C40 / row 38 | `979bc30` | `0baad07` | `a362be2` |
| C41 / row 39 | `25ae37b` | `39c48ad` | `897305d` |
| C42 / row 40 | `2795550` | `d7ba41f` | `5763a55` |
| C43 / row 41 | `51bea86`, `5efa571` fixture isolation | `5756a46` | `c1afa73` |
| C44 / row 42 | `bbe53c7` source record, `ab44f8e` RED | `f3ea6e3` | `800ae4c` |
| C45 / row 43 | `ffee421` RED; `06cf515` source record | `5fc0e30` | `725cd21` |
| R20 stop / no run | — | — | `c068042` |
| Task 3 review and closeout | — | — | `c0f5181`, `553b310` |

The recorded row is authoritative when a subject's rerun number differs from
the table item or cumulative C. For example, row 35 is the actual C37 MOVE.L
indexed-store observation, recorded by `d9bfa10` whose subject says rerun 35.
Other earlier subjects mix table item numbers and C values, and several RED/
GREEN subjects use descriptive wording instead of the plan's requested exact
format. The measured 79-commit ledger includes the earlier blocked attempt,
its reviewed G3 correction, all counted-row work, and closeout. This is an
honest crosswalk; it does not claim that historical subjects were compliant.

### Deviations from Plan

1. **Historical commit naming/crosswalk:** some existing RED, GREEN, and row-record subjects do not use the plan's exact `rerun <k>` format or align their number with the table item. The actual row-to-commit mapping is preserved above; no history was rewritten or fabricated.
2. **Rule 3 — verification blocker:** the prescribed rerun-section privacy check initially found a full plan-head commit ID in older precondition prose. It was shortened to the unique 12-character Git abbreviation, verified to resolve, and the exact check then passed. No runtime behavior changed.

### Issues and remaining boundary

The R20 stop is intentional and satisfies this plan's named open-end criterion. It does not complete GAME-02 or Phase 05. `tests/chips/Z80-ADMISSION.md` must be added to a later plan's ownership and updated to state the exact rights-clear synthetic command/NMI/reply workload while preserving private-driver and physical-board uncertainty. The first next GSD command is `/gsd-plan-phase 05 --ws first-playable-game --gaps`; no later plan was dispatched here.

`open: independent reviewer (05-28 automatic focused review)` remains carried. MEDIA-03, MEDIA-04, and GAME-02 remain pending. No selected-game or physical-hardware acceptance is claimed.

## Self-Check: PASSED

The canonical summary exists; all 67 task-commit references listed in its
crosswalk resolve as ancestors. The persisted ledger measures 79 commits from
the recorded plan head to `553b310`, and the realized diff measures 35,450
estimate tokens (characters divided by four). The plan-head endpoints resolve.
The changed-file stub scan found no added TODO/FIXME/placeholder patterns. The
final metadata commit is separate from the measured 79-commit plan count.
