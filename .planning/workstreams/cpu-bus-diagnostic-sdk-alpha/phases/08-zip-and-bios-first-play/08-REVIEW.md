---
phase: 08-zip-and-bios-first-play
reviewed: 2026-11-11T17:20:41Z
depth: standard
files_reviewed: 4
files_reviewed_list:
  - docs/rights-inventory.md
  - tests/fixture/rights-manifest.json
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_retroarch_smoke.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
  necessity: 0
status: clean
---

# Phase 08: Code Review Report

**Reviewed:** 2026-11-11T17:20:41Z
**Depth:** standard
**Files Reviewed:** 4
**Status:** clean

## Summary

This is the current four-file incremental review gate. The established prior review coverage was 47 source files at diff base `28a997d9f3605e7ec1be6c72f0531b6be2dd629b`; the prior version of this canonical review also recorded a later 63-path review. This update carries forward its resolved findings and follow-up provenance. The current gate re-reviewed only the four files listed in the frontmatter and does not claim the prior 47-file scope was reviewed again today.

The review covered the live audio-frame snapshot reader, the owned-process RSS exit-readback grace, and the rights fingerprint updates. The changed rights-manifest sizes and SHA-256 values match the current files; their recorded source revisions resolve to ancestor commits whose blobs match those fingerprints. No confirmed correctness, security, or maintainability defects were found. This review did not run tests, builds, or frontend automation; the retained phase evidence and focused RSS repair review remain separate provenance.

## Narrative Findings (AI reviewer)

No open findings in the current incremental scope.

### WR-01 (resolved): Profile-probe regression was absent from the recurring positive suite

**Original finding:** The regression at `tests/mvs/test_mvs_qualification.py:4571` had been registered only under the uninvoked `archive-mutation` mode. The CTest and `verify_sdk` routes run `--mode positive` for `mvs_import_contract`.
**Resolution:** The worktree removes the misplaced registration from `archive-mutation` and adds it exactly once inside the `positive` branch after the candidate-statistics test (`tests/mvs/test_mvs_qualification.py:9697-9707`). The test-name search confirms one definition and one positive-suite registration. The exact verifier denominator remains the outer named CTest inventory, so no `verify_sdk.py` change is needed. The orchestrator reported the focused candidate-bound and wrong-SHA controls passed in 1.629 seconds; this reviewer did not rerun them.

### Fixture-only follow-up — 2026-11-11

Reviewed the five-line `_exited_unreaped` mock in `Phase08RecoveryCliTests._run_ordinary_main` (`tests/mvs/test_mvs_qualification.py:1752-1756`). Its synthetic `FakeProcess` exposes explicit `returncode` state; the mock maps that state to running/exited without calling OS wait APIs on fake PIDs. The change is scoped to this fixture and leaves production lifecycle guards and assertions unchanged. The orchestrator reported all three recovery CLI controls passed; this reviewer did not rerun them. No new finding.

### Observer-fixture follow-up — 2026-11-11

Reviewed the added `return_value=False` mock around `test_visible_notification_reaches_report` (`tests/mvs/test_mvs_qualification.py:591-598`). The fixture's `OwnedProcess` is synthetic and its `poll()` reports it remains live; explicitly modeling `_exited_unreaped` as false lets the real observer path continue without asking the OS to wait on PID 731. Assertions and production code are unchanged. The orchestrator reported all 16 focused recovery CLI/observation tests pass; this reviewer did not rerun them. No new finding.

---

_Reviewed: 2026-11-11T17:20:41Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
