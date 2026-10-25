---
phase: 05-selected-mvs-boot
reviewed: 2026-10-15T03:29:31Z
source_revision: 9fdf0826100de03b492d4e234ff3e767f8d0c18d
depth: deep
files_reviewed: 17
files_reviewed_list:
  - CMakeLists.txt
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/rights-inventory.md
  - docs/testing.md
  - src/instance.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/mvs/qualification_failure_driver.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/sdk/test_evidence.py
  - tests/sdk/test_matrix_evidence.py
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/sdk_evidence.py
  - tools/verify_sdk.py
findings:
  blocker: 1
  warning: 1
  total: 2
status: issues_found
---

# Phase 05-30 Repair Review

**Reviewed:** 2026-10-15T03:29:31Z  
**Depth:** deep  
**Files reviewed:** 17  
**Source revision:** `9fdf0826100de03b492d4e234ff3e767f8d0c18d`

## Summary

I reviewed the repair diff from immutable `REPAIR_BASE` `3e724e76e04e9522c23865acbcb32ce8dc0daefb` through exact HEAD `9fdf0826100de03b492d4e234ff3e767f8d0c18d`, including the test-first wrapper correction and the subsequent rights-row refresh. The diff exposed one blocker and one warning; both are fixed at this HEAD, so there are **zero open review findings**. The fixes, evidence, and still-open external gate are recorded below.

The private diagnostic state is per MVS image, retains the first native cause, counts completed main-CPU instructions across bounded run chunks, and does not alter the public ABI or guest state. The producer emits coarse allowlisted categories; the wrapper owns `not_started` / `attempted` / `uncertain` accounting. The compiled failure driver uses synthetic inputs and the production qualifier/core path with test-only hooks; production linking does not include those hooks. The disabled-NMI guest control is tied to fetched S25b–S25e mapping evidence and is explicitly not a physical-hardware claim. I found no game or BIOS bytes in the new driver or test fixture rights rows.

Applying the project's METHODOLOGY role synthesis: timing and core-ownership concerns support recording the first failure and completed instructions at the native instance; API, privacy, and scheduler concerns support keeping the output coarse and the attempt count host-owned; testing and oracle concerns support the synthetic producer-to-wrapper regression and pinned S25 ancestry. No new informational or advisory-only finding remains to trigger another repair round. The unchanged G3 ownership/source guard, its tests, and the 05-13 plan were not edited or weakened in this diff. I did not claim a fresh G3 result at the final rights-only HEAD.

## Narrative Findings (AI reviewer)

### CR-01: Non-object runner JSON could discard a counted attempt — BLOCKER, fixed

**File:** `tools/mvs/qualify_local_boot.py:509-513`  
**Issue:** After the wrapper marked the native launcher as attempted, `safe_result` previously assumed decoded producer JSON was an object and called `.get`. Valid top-level JSON values such as `[]`, `null`, `7`, or a string could raise `AttributeError` outside the wrapper's JSON/type-error handling. The wrapper would then fail to return its local receipt, losing the attempted/uncertain accounting needed to consume C47 conservatively. This was a real blocker in the intermediate repair diff.
**Fix and disposition:** The final code rejects non-dictionaries with a generic `native_qualification_failed` result while preserving wrapper-owned state through `{**safe_result(decoded), **base}` at `qualify_local_boot.py:738-749`. The added regression at `tests/mvs/test_mvs_qualification.py:503-515` exercises all four valid non-object shapes and asserts `attempted`, redaction, and failure status. The focused regression passed at `d32a24e`; the test and implementation are unchanged at final HEAD `9fdf082`. No selected observation was run.

### WR-03: Qualification test rights digest lagged its source — WARNING, fixed

**File:** `docs/rights-inventory.md:90`  
**Issue:** After the regression test changed in `e6aaa6a`, the then-current rights row still recorded the previous test-source digest and revision. That made the source/license evidence stale and prevented treating the rights gate as current.
**Fix and disposition:** At final HEAD, the row records SHA-256 `ad22a9e1b1c71abcb993aebc4fdbe42bd652d3af22d69247c40f38e9ef707642` and immutable source revision `e6aaa6a5f50ddc1086218e82c14d396d01768acd`. I independently verified the current file hash matches the row. The affirmative MIT/provenance rows for the new synthetic driver and the existing affected tests are present; no owned CPU manifest or third-party rights row was changed.

### Prior review findings and required plan scope

- **WR-01 (native failure stage/progress discarded): closed.** The former generic status path is now backed by the private first-error record and completed-instruction accounting (`src/instance.c:161-177, 235-245, 2157-2165`), mapped by the producer (`tools/mvs/mvs_qualify.c:206-219, 289-300`) and validated by the wrapper. The synthetic driver tests before/after-main-progress, sound failures, per-instance isolation, and first-error precedence (`tests/mvs/qualification_failure_driver.c:59-105`; `tests/mvs/test_mvs_qualification.py:1339-1378`). Docs state that this is diagnostic metadata, not guest state or a selected-boot qualification.
- **WR-02 (stale C27 continuation): closed.** The first notice in `05-27-RESUME.md:1-5` now says the receipt is superseded at C46/R22, prohibits replaying its old C27/C45/C46 instructions, and points to current planning; the original bytes remain below the separator. The 05-27 summary remains historical and unchanged by this repair diff.
- **G-05-R30-01 / first-error and completed-instruction semantics:** covered by the current native record and synthetic driver. Per-image initialization clears the record and progress (`src/instance.c:1275-1281`); the record helper preserves the first valid event (`src/instance.c:161-177`). `guest_executed` derives only from completed main-CPU instructions (`src/instance.c:235-245`), not elapsed cycles, fetch attempts, IRQ entry, or Z80 ticks. The producer serializes only the approved component/stage/reason tokens; the wrapper rejects malformed native failure fields.
- **Wrapper invocation accounting:** pre-entry importer rejection remains `not_started`, launcher exceptions become `uncertain`, and launch is marked `attempted` immediately before native execution (`tools/mvs/qualify_local_boot.py:723-749`). Producer JSON cannot overwrite that state because wrapper fields are merged last. Four non-object producer shapes now retain the counted attempt.
- **G-05-R30-02 / disabled-NMI S25 ancestry:** the synthetic control at `tests/mvs/test_mvs.c:2121-2178` confirms a pending command, unchanged reply, and untouched handler RAM while NMI is disabled, then guest-I/O enable, command consumption, guest-derived reply, and reset clearing. The pinned source rows S25b–S25e are at `docs/mvs-media.md:809-813`; documentation limits the claim to synthetic mapping evidence.
- **Synthetic driver architecture/privacy:** `CMakeLists.txt:550-581, 621-627` registers the diagnostic test target with test-only hooks separately from production. `tests/mvs/qualification_failure_driver.c` exercises two native instances and reports generic machine outcomes; the wrapper strips unapproved details. No public ABI, selected media, private identity, path, or raw native diagnostics are added to the public report.
- **G-05-R30-03 / resume ancestry:** the supersession notice is prepended; the historical 05-27 summary and original resume body remain preserved. The repair did not transfer 05-28 or 05-13–17 product ownership.
- **Exact G3 ownership and source/license rights:** `05-13-PLAN.md`, `tools/g3_source.py`, and `tests/tools/test_g3_source.py` are unchanged from `REPAIR_BASE`; no CPU source/state manifest refresh or waiver is present. Rights metadata binds changed test sources to exact committed bytes. A G3 pass at final `9fdf082` remains for the executor to establish; this review does not substitute a source-diff check for that gate.

## External gate and observation status

The optional observation remains **BLOCKED by the external owned-Debug gate**, independently of the now-closed code-review findings. The recorded run at source revision `e3cdebb395ca1ace8a6a54fe1fb4b309372c18c5` completed 66 cases: 65 passed and `owned_cpu_inventory_check` failed because the `CMakeLists.txt` source-manifest record was stale (`docs/testing.md:522-530`). No owned CPU manifest was refreshed or waived. No sanitizer/current-SDK gate followed the failure, and no selected observation has run. This review did not rerun aggregate gates or invoke selected media; a focused wrapper regression passed at `d32a24e`, before the final documentation-only rights refresh.

The external 65/66 result prevents the one optional observation despite zero open review findings. Preserve the failure and stop; it is not evidence of a newly established CPU defect and must not be rerun away here.

---

_Reviewed: 2026-10-15T03:29:31Z_  
_Reviewer: gsd-code-reviewer (independent repair review)_  
_Depth: deep_
