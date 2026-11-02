# Phase 09 Plan 09-01 Handoff

**Plan 09-01 is complete. Phase 09 remains incomplete.** The route/profile,
archive-layout and matched callback-audio deliverables passed their current
acceptance criteria. Plans 09-02 through 09-04 have not started.

## Accepted evidence

- **Task 09-01-01:** The latest current-identity Task-01 route receipt passes
  validation. It binds the approved selector-parent evidence, the fresh active
  HUD, readiness exactly 360 neutral guest rows after the baseline, the frozen
  40-row exchange and post-exchange visual delta. The active exchange starts at
  guest row 3393 and ends at 3432. The route used the fixed 3,600 guest-row,
  3,660 frontend-row and 180-second limits. Its private frame-budget receipt
  estimates 3,560 frontend iterations and retains the required 32-row reserve.
- **Task 09-01-02:** The selected LB2 archive layout and bounded candidate
  resolver have generated boundary, ambiguity, allocation-failure and
  concurrency coverage. The existing MSX contracts remain covered.
- **Task 09-01-03:** Both saved audio children passed their individual checks
  with the same guest-aligned 120-row window and callback identity. A post-hoc
  comparison, bound to the unchanged original failed pair receipt, both child
  receipts and the comparator source digest, passes the authorized cumulative
  sample-count boundaries: shared pre-action prefix, each 30-row block,
  post-action suffix and full window. It also confirms exact prefix PCM,
  nonempty blocks, equal full-window sample totals and a nonempty differing
  action suffix. Per-row counts remain attached for diagnosis.

## Audio acceptance correction

The first paired receipt remains preserved with its original strict per-row
sample-count failure. Core frame records showed a one-sample redistribution
between adjacent rows while window and accepted block totals remained equal.
The plan, comparator and documentation now make those cumulative boundaries
the equality gates, keep exact PCM equality for the shared prefix, require
nonzero PCM in every 30-row block and a nonempty differing post-action suffix,
and retain per-row sample counts as diagnostics. The offline post-hoc result
does not rewrite or relabel the original failed receipt and required no further
RetroArch run.

Focused verification passed after this correction: 143 frontend contract
tests, `libretro_lb2_route_contract`, Python syntax checks and `git diff
--check`. The saved comparison was independently recomputed from the private
child PCM and matched the bound post-hoc result. All captures and raw PCM stay
under the ignored local qualification tree.

## Handoff

Do not start Plan 09-02 in this execution step. The exact next command after
the user resumes the workflow is
`$gsd-execute-phase 09 --ws cpu-bus-diagnostic-sdk-alpha`; it will skip this
completed plan and continue with the remaining Phase 09 plans. Phase 09 is not
complete. `LOAD-02` and `PLAY-02` are complete at this plan boundary; `FRONT-04`
and `STATE-05` remain phase-level requirements in progress. No RetroArch
process remains running. Context can be cleared after checking this handoff
and the current `STATE.md`.
