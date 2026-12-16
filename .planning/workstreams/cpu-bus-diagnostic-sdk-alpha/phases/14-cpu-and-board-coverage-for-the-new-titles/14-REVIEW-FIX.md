---
phase: 14-cpu-and-board-coverage-for-the-new-titles
fixed_at: 2026-12-15T20:33:34Z
review_path: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-REVIEW.md
iteration: 1
findings_in_scope: 3
fixed: 3
skipped: 0
status: all_fixed
---

# Phase 14: Code Review Fix Report

**Fixed at:** 2026-12-15T20:33:34Z
**Source review:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-REVIEW.md`
**Iteration:** 1

**Summary:**
- Findings in scope: 3 (warnings only; `fix_scope: critical_warning`)
- Fixed: 3
- Skipped: 0

The six Info findings (IN-01 through IN-06) are out of scope for this pass and
remain open in REVIEW.md. No `experiments/owned_cpu/cpu.c` change was made
(IN-05 dead branches) and the absolute-path regex was not broadened (IN-06);
neither was required by a warning fix.

## Fixed Issues

### WR-01: `decoded_form` bypasses the path-free guarantee applied to `note`

**Files modified:** `tools/mvs/qualify_local_lastblad.py`, `tests/mvs/test_qualify_local_lastblad.py`
**Commit:** `d36bb69b`
**Status:** fixed
**Applied fix:** Added a `_validate_form` helper that requires a non-empty
string with no absolute path and called it from both `record_native_fault` and
`set_disposition` before `decoded_form` is written to the ledger. Added
`test_refuses_absolute_path_in_decoded_form` for both the record and
set-disposition paths; the record test also asserts no ledger file is created.

### WR-02: Re-recording a receipt creates duplicate sites and bricks `set-disposition`

**Files modified:** `tools/mvs/qualify_local_lastblad.py`, `tests/mvs/test_qualify_local_lastblad.py`
**Commit:** `c249944c`
**Status:** fixed: requires human verification
**Applied fix:** Before appending, `record_native_fault` now returns
`{"recorded": False, "duplicate": True}` when an existing site has the same
`pc`, `opcode` and `receipt_sha256`; the CLI prints a `no-op` result. Added
`test_re_recording_same_receipt_is_a_duplicate_no_op`, which records twice,
asserts one site remains, and confirms the single site is still closeable (no
`ledger site is ambiguous`). Marked for human verification because the dedupe
key is a behavior/state-handling decision.

### WR-03: `set-disposition` silently rewrites an already-closed site

**Files modified:** `tools/mvs/qualify_local_lastblad.py`, `tests/mvs/test_qualify_local_lastblad.py`
**Commit:** `db6b5109`
**Status:** fixed: requires human verification
**Applied fix:** `set_disposition` now fails closed with
`"ledger site is already closed"` unless the matched site's current
`disposition` is `open`, and the docstring documents the new precondition.
Added `test_refuses_already_closed_site`, which confirms a `fixed` site is not
inverted to `deferred` and its existing `fix` is preserved. Marked for human
verification because the change alters ledger state-handling semantics.

## Verification

- `python3 tests/mvs/test_qualify_local_lastblad.py` — 28 tests pass (24
  pre-existing + 4 new).
- `ctest --preset owned-debug-isolated -R '^mvs_qualify_local_lastblad$'` —
  passed.
- Verification ran in the **main checkout**, not an isolated worktree:
  `workflow.use_worktrees` is `false` in `.planning/config.json`, so fixes were
  edited and committed on the current branch directly.

## Rights cascade input (for the orchestrator)

The driver digest changed, so the rights cascade must be refreshed by the
orchestrator; the fixer did **not** edit the manifest or inventory.

- `tests/mvs/test_qualify_local_lastblad.py` — tracked in
  `docs/rights-inventory.md` (`kind: test-tool`).
  - old sha256: `aa198444db6ebec3ed333f651da9520bd24c50b8c43715e552875ebf4c155dfa`
  - new sha256: `f3dcf7e5cb74ffdc298c9eec9c5f8bf9c6ba6c1a5fb8e703d0a9579bebffd0db`
  - old `source_revision`: `800957f7a6bfa41987897b43f7d372d6f8266f17`
- `tools/mvs/qualify_local_lastblad.py` — no entry in
  `tests/fixture/rights-manifest.json` or `docs/rights-inventory.md`, so no
  digest row to refresh. Current sha256:
  `45e530717a571d371db7340cc06f51ff5bb85c225f2239388246e30c04f8f9ee`.

---

_Fixed: 2026-12-15T20:33:34Z_
_Fixer: Claude (gsd-code-fixer)_
_Iteration: 1_
