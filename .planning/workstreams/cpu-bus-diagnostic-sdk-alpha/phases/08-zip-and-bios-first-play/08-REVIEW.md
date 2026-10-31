---
phase: 08-zip-and-bios-first-play
reviewed: 2026-10-31T03:35:37Z
depth: standard
files_reviewed: 15
files_reviewed_list:
  - docs/native-save.md
  - docs/rights-inventory.md
  - src/libretro/libretro_core.c
  - tests/fixture/rights-manifest.json
  - tests/libretro/callback_harness.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_frontend_registration.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/sdk/test_matrix_evidence.py
  - tests/workflow/test_phase08_completion.py
  - tests/workflow/test_public_content.py
  - tools/public_content.py
  - tools/sdk_evidence.py
  - tools/verify_sdk.py
  - tools/workflow/phase08_completion.py
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
status: issues_found
---

# Phase 08: Code Review Report

**Reviewed:** 2026-10-31T03:35:37Z
**Depth:** standard
**Files Reviewed:** 15 repair files
**Status:** issues_found

## Summary

This is a focused cumulative re-review of 15 explicit repair files: the original 13 plus the two final RSS-sampler repair files `tests/libretro/retroarch_smoke.py` and `tests/libretro/test_retroarch_smoke.py`. The original 47-file review remains available from commit `25b6748a` at this path; retrieve it with `git show 25b6748a:.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-REVIEW.md`. This report does not repeat that unchanged review scope.

The repair code addresses prior findings CR-01, WR-01, WR-03, and WR-04. The final sampler repair also fixes the child-reaping race and stops sampling when its owned frontend exits. WR-02 remains the only unresolved warning carried forward from the original review. No additional defect was found in the final repair hunks.

The saved focused security recheck reports 16 completion tests and 8 additional safety probes passing at `3641e388`; its completion-tool and test hashes match the reviewed files. At frozen source `05e8211c`, the current inventory audit reports 58 frontend rows, 116 global items, and no current-byte or ancestry errors. The final sampler source and regression test rows match their SHA-256 digests and exact source blobs at `a5310b9e`, which is an ancestor of the frozen source; the rights manifest and outer inventory row also match their recorded digests and ancestry. The current-source scanner exception remains bound to the exact `retroarch_smoke.py` digest and only the `machine-identifier` rule; its regression checks reject changed bytes and other paths/logs.

I did not run tests. The saved `rss-module-green.log` reports 240 passing module tests, including the RSS sampler cases and leader-sweep controls; `rss-disposition-green.log` reports the scoped scanner-disposition regression passing. However, `build/phase08-final-closure/summary.json` at review time records inventory, CI-policy, and public-content stages only, with no completed recurring frontend-suite stage; the current `frontend.log` has no terminal result. The recurring frontend suite and remaining gates are therefore still unverified here. Phase 08 remains incomplete: all six requirements are Pending, GUIHOLD remains active, and private ZIP gameplay, visible notification, retry/sentinel behavior, actual memory high-water, and publication are not verified.

## Narrative Findings (AI reviewer)

### Prior findings addressed by the repair

- **CR-01 (BLOCKER): Failed shipping proof can leave DEL-07 marked Complete** — addressed in `tools/workflow/phase08_completion.py:442-479`. Failed shipping verification now records the error, reacquires the lock, demotes DEL-07, and writes no execution summary. The focused security receipt records the targeted completion tests and refusal probes above.
- **WR-01 (WARNING): An unused adjacent BIOS path can prevent use of a valid system BIOS** — addressed in `src/libretro/libretro_core.c:1135-1157`. The system BIOS is read first and the adjacent candidate is derived only when fallback is needed. The callback harness contains near-limit-path regressions; this review did not rerun them.
- **WR-03 (WARNING): New source changes lack current rights and provenance closure** — addressed in `tests/fixture/rights-manifest.json` and `docs/rights-inventory.md`. The current inventory audit and the independent 11-row byte/blob check found no mismatch or missing first-party repair row.
- **WR-04 (WARNING): New build-identity and completion regressions are outside recurring test execution** — addressed in `tools/verify_sdk.py:3256-3318,3377-3394`. The frontend suite runs both modules through unittest discovery, pins the expected method IDs, requires positive assertion counts, and rejects missing/duplicate test output, skips, failures, and errors. Its temporary `sitecustomize` wrapper delegates each original `TestCase` assertion method and only counts calls in the child process; it does not replace the assertion behavior. The actual current `suite_frontend` run is still pending in the saved closure summary.

- **Final sampler repair (no new finding):** `tests/libretro/retroarch_smoke.py:3044-3082` now uses the existing non-reaping frontend-exit check before and after `/bin/ps` readback. This keeps an exited direct child unreaped until the owned process-group cleanup and discards a readback if the child exits during sampling. The added tests use a real owned Python child with deterministic synthetic RSS output, assert an already-exited leader remains unreaped until the group sweep, exercise exit during readback, and reject invalid PIDs, invocation IDs, and sampling bounds. No GUI or actual RetroArch launch was performed.

These prior IDs and titles remain here for traceability; they are excluded from the current finding counts above because the repaired code no longer exhibits the reviewed defects.

### Warnings

### WR-02: The ZIP qualifier cannot record a passing notification observation

**WARNING** — carried forward unchanged from the original 47-file review; `tools/mvs/qualify_local_boot.py` was outside this repair re-review's 15-file scope.

**File:** `tools/mvs/qualify_local_boot.py:6532-6542`

**Issue:** Every ZIP qualification run still sets `notification_outcome` to `unknown`, while `_phase08_zip_acceptance_complete` requires `pass`. No supported producer binds an actual notification observation to the same frontend/input/configuration evidence. This leaves the ZIP acceptance report incomplete even if its other predicates pass. The missing observation must remain unknown; callback tests or an unbound witness cannot claim the GUI result.

**Fix:** Add a producer for a real notification observation bound to the same run's identities and evidence. Keep absent or unverified observations incomplete. Do not infer a pass from callback tests or a free-form value. GUIHOLD remains active; this finding is deferred unfinished work, not accepted risk, a pass, or a human-only confirmation step.

---

_Reviewed: 2026-10-31T03:35:37Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
