---
phase: 05-selected-mvs-boot
reviewed: 2026-10-16T01:39:25Z
depth: deep
files_reviewed: 4
files_reviewed_list:
  - AGENTS.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-33-PLAN.md
  - 05-33-control.py (ignored helper; private directory omitted)
  - Ignored immutable entry/checksum pair and sidecar inventory (private names omitted)
findings:
  critical: 1
  warning: 0
  info: 0
  total: 1
status: issues_found
preflight_verdict: blocked
---

# Plan 05-33 Independent Pre-call Review

**Verdict:** BLOCKED. The private C47 evidence and input identities have no independent trust anchor outside the mutable entry/checksum pair. The tracked C1–C47 rows remain fixed by the pinned Git base, but the helper cannot prove that the private report, process receipt, and inputs match their historically retained bytes.

The reviewed range starts at original base `313976dfeba381a9262cda1077f36593eb29fb9c` and ends at the current tracked/index/worktree state. `HEAD` equals that base, the index has no staged changes, and there are no source diffs; only the pre-existing unrelated planning/configuration changes remain. The read-only pre-observe entry check passed and found no C48+ reservation or result state. No reservation or selected native call was made.

## Narrative Findings (AI reviewer)

### CR-01: BLOCKER — Private C47 evidence identities are not independently anchored

**File:** `05-33-control.py:611-655` (ignored helper; private directory omitted)

**Issue:** `immutable_sidecar_map_valid` checks the checksum sidecar against `snapshot_inventory` embedded in the same entry, and validates only the snapshot key set against a fixed constant. `verify_entry` then trusts that pair and the paired sidecar contents. The pre-call check does bind `historical_table_sha256` to the live tracked table rows, and the current private table copy matches those rows, so the public C1–C47 table itself remains fixed by the pinned Git base. However, the parent receipt is checked only for preserved-path values; it does not bind the entry/checksum pair or the private C47 report, process receipt, and input identities. Read-only file modes do not authenticate those files. A coordinated rewrite of the entry, inventory, checksum sidecar, and associated private snapshots can therefore redefine the private C47 evidence and input identities while keeping the pair internally consistent.

**Fix:** Before any gate or candidate check, compare the entry, checksum sidecar, parent receipt, and retained C47/input identities against digests in an independently trusted pre-existing coordinator receipt. Add a negative control that rewrites the entry inventory and checksum sidecar together and verifies refusal. Do not recapture or bless a new baseline; if the exact original pair and private identities cannot be independently reconstructed, keep this plan halted and create a future plan whose coordinator captures the anchor at exclusive entry creation.

### Addressed controls reviewed

The current helper revalidates C48 wrapper stdout, stderr, and raw-report identities before C49 eligibility. TSan command validation checks effective debug-symbol and frame-pointer flags, with negative controls for appended `-g0` and `-fomit-frame-pointer`. G3 rejects a zero-commit aggregate; the synthetic positive fixture is nonzero. The gate closure now also binds the segment-3 commit-set identity and rejects shallow history, replacement refs, and nonempty grafts, with a synthetic refusal control. These are code/control changes reviewed in place; I did not execute the helper self-test or gate suite in this review.

**Checks performed:** Python AST parse passed; read-only `verify_entry(before_observe=True)` and current history identity checks passed; tracked/index/worktree status and the base-to-HEAD range were inspected. The exact Plan 05-33 gate suite was not run. This verdict blocks all selected calls until the baseline has an independent trust anchor.

## Final Closeout Artifact Review

From pinned base `313976dfeba381a9262cda1077f36593eb29fb9c`, I independently
reviewed the current summary, validation record, gap ledger, STATE, and ROADMAP
updates. Their counts, pending requirements, and next route agree; they preserve
the zero-call boundary and expose no private paths, archive names, or private
digests. The tracked C1–C47 validation bytes remain unchanged. These halt
artifacts are safe to commit, while the execution verdict above remains
**BLOCKED**. No gate suite, reservation, or selected call was run in this final
review.

**Reviewer:** gsd-code-reviewer (gpt-6-luna, xhigh)
