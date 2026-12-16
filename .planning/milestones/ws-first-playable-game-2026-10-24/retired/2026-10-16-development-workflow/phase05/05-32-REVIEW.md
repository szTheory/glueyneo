---
phase: 05-selected-mvs-boot
reviewed: 2026-10-15T17:07:09Z
depth: deep
files_reviewed: 8
files_reviewed_list:
  - tools/owned_cpu/inventory.py
  - tests/owned_cpu/test_inventory.py
  - experiments/owned_cpu/state-inventory.json
  - experiments/owned_cpu/source-manifest.json
  - docs/testing.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-GAP-LEDGER.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-SECURITY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Plan 05-32: Independent Review

**Reviewed:** 2026-10-15T17:07:09Z
**Depth:** deep
**Files Reviewed:** 8
**Status:** clean

## Summary

The repair and its evidence pass the same-run review. The complete committed range from `3e537838f556edbe93bb2400efaf6bd213677668` through `e48d1947cba8f96394b06c14400f471f3298df99` contains the five declared repair paths and three Plan 05-32 evidence documents. I found no unresolved code, identity-cascade, privacy, or gate-integrity finding.

The original entry manifest has two snapshot pointers that still do not resolve at their recorded names. The supplemental pointer-resolution record preserves the immutable entry and checksum-sidecar identities and maps both to checksum-bound aliases. I independently verified the 47 protected items, both aliases against their exact fixed-base blobs, and the capture ancestry. This closes the evidence-completeness concern for this review; the original manifest alone remains non-self-contained and future readers must retain the supplemental mapping.

## Scope and Working-Tree Boundary

Reviewed the full fixed-base-to-HEAD range, including the five repair paths:

- `tools/owned_cpu/inventory.py`
- `tests/owned_cpu/test_inventory.py`
- `experiments/owned_cpu/state-inventory.json`
- `experiments/owned_cpu/source-manifest.json`
- `docs/testing.md`

The only other committed paths are `05-GAP-LEDGER.md`, `05-SECURITY.md`, and `05-VALIDATION.md` in the Plan 05-32 phase directory. No additional committed source paths changed. No staged paths are present. The worktree has three modified planning files and one untracked planning file (`.planning/config.json`, `.planning/preparation/2026-10-04-gsd-verification-loop.md`, `.planning/workstreams/first-playable-game/STATE.md`, and `.planning/preparation/2026-10-09-sibling-lessons.md`); none overlaps the five repair paths. These unrelated worktree edits were left untouched.

## Evidence Checks

- **Immutable entry and ancestry:** The entry names the exact repair base, which is an ancestor of HEAD. Its five repair rows and 46 snapshot rows agree with the checksum sidecar's 47 protected items. All 47 items match their sidecar hashes. The entry capture predates the first repair commit. The two stale pointer names remain unresolved in the immutable entry; the supplemental mapping and its aliases independently match the sidecar and the corresponding blobs at the fixed base.
- **G-05-R32-01 — test-first repair and actual GREEN controls:** The recorded RED run contains both new entry-point regressions and fails before the first repair commit. I ran the focused Python suite: 13/13 pass. The real `inventory.py self-test` and `inventory.py check` both pass; the latter reports 31 fields, 10 compiled sources, zero runtime mutable globals, and zero callback-owner mutation. The tests exercise the real `run_self_test`, the named `reset_signal_events` control, the four manifest mutations, and suppressed or misreported named-control failures (`inventory.py:503`; `test_inventory.py:163,217`).
- **G-05-R32-02 — identity cascade:** The exact validator passed. Only the two declared Python `source_hashes` values change; exactly three manifest records change their `sha256` values. All 38 manifest paths retain their order, all other record metadata is unchanged, the CMake record is unchanged, and captured CPU/header/private-state/timing/acceptance/oracle/budget/scanner/rights identities remain unchanged.
- **G3, ownership controls, and privacy:** The exact G3 command passed after HEAD: 189 segment-3 commits, 196 media-digest records, 49 local media-name records, and zero guest-PC matches. All five AL32 paths passed the actual extracted guard; owner/path negative controls rejected owner 33 with an AL32 path, owner 32 with undeclared `src/instance.c`, and owner 31 with an AL32 path. The inverse migration reproduces the 05-31 guard byte-for-byte. The public-content scanner, rights inventory, and relevant CMake files are unchanged in the reviewed range.
- **Current saved gates:** Owned Debug 66/66; SDK Debug 18/18; matrix controls 8/8; evidence 28 cases/62 assertions; owned ASan/UBSan 66/66; SDK ASan/UBSan 53/53; SDK MVS/Z80 TSan 16/16 with no exclusions; pinned MVS source checks, Z80 source/state/license check, and qualifier freshness pass. The docs/content/history scan passes with 48 rights rows, 136 current source files, 3,724 history files, and zero findings. Raw private diagnostics were not reproduced here.
- **Security register:** The current parser sees 137 rows: 102 closed, 28 high-open, and seven medium-open, with no accepted risk. The consistency check passes. The `--require-closed` check fails on the 28 genuine high-open threats as intended. T-05-108 remains open pending final observation routing; the review does not misstate that downstream status as closed (`05-SECURITY.md:171-185,227`).
- **C46/R22, 05-13, and observation boundary:** The captured validation file matches the fixed-base file, and the shared rerun table is byte-identical through this change; its latest state remains C46/R22. `05-13-PLAN.md` is unchanged from the fixed base. Its exact precondition does not treat the current replan-required R22 row as an entry, and Condition B still means budget exhaustion with sustained forward progress; no such result is inferred here. Local media archives and a parseable configuration are present, but selected-media qualification remains unverified because the qualifier was not run. No observation/reservation record or C47 row exists. This review did not invoke the selected qualifier or consume C47.

## Narrative Findings (AI reviewer)

No BLOCKER, WARNING, or INFO findings remain open. The stale embedded snapshot pointers are recorded above as a non-blocking evidence limitation: the immutable capture stays unchanged, while the supplemental resolution is independently verified for this review.

## Disposition

**CLEAR** for the same-run Plan 05-32 repair review. This verdict covers the reviewed repair and evidence range only. C47 routing, selected-media qualification, 05-13 readiness, Phase 05 completion, and GAME-02 acceptance remain separate and unclaimed.

_Reviewed: 2026-10-15T17:07:09Z_
_Reviewer: gsd-code-reviewer (independent same-run review)_
_Depth: deep_
