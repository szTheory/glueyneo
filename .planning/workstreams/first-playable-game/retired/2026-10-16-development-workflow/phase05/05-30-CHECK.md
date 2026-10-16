# Plan Check — Phase 05 Gap Repair (05-30)

## VERIFICATION PASSED

**Phase:** `05-selected-mvs-boot` — selected private MVS boot to guest attract/start
**Plans verified:** 30-plan readiness/dependency graph; revision recheck of 05-30 and direct 05-28 handoff consequences
**Status:** The two blockers from the first review are resolved. No current plan-check issues remain.

### Resolution audit

The MVS lane inventory gap is resolved. 05-30 now declares both `tools/verify_sdk.py` and `tests/sdk/test_matrix_evidence.py` in its file ownership and Task 1 explicitly updates the MVS inventory to the exact ten registered test names. The exact-inventory regression must reject omission of the newly added case; Task 3 runs that regression, the complete `mvs_` selection, and records the new measured denominator in current documentation/evidence while retaining historical nine-case receipts as dated evidence.

The C47 boundary is now attempt-based and explicit. Wrapper-owned `qualification_invocation_state` is independent of `guest_executed`: an immediate native error before any completed instruction is attempted and spends C47 even when progress is false; timeout/lost result or uncertain entry also spends C47. C46 remains only for a proven pre-entry failure with zero native-launcher calls and `not_started`. Planned synthetic controls cover the zero-instruction native return, importer rejection with no runner call, and uncertain/timeout result. Task 3 preserves the single-observation bound and forbids a free retry (`05-30-PLAN.md:163-165, 170-172, 218`).

### Direct guard and probe checks

Compared the eight existing G3 copies in 05-25/27/28 against `git show HEAD`. After removing only the new AL30 row and the owner-regex extension, each command is byte-identical to its HEAD version; AL24–29 and the outer scan/disposition guards are unchanged. All nine current copies across 05-25/27/28/30 contain the identical AL30 allowlist of exactly 17 declared non-planning paths, including both inventory consumers.

The refreshed supplied probes have no read error. Verify-paths has 190 entries, zero blocker/warning counts, and reports every entry `not_applicable`; this does not establish path resolution. Failure-directions has 190 entries; all 12 commands in 05-30 and all six in 05-28 are `ok` with severity `none`. Its 14 global blockers remain confined to historical executed Plans 01–05 and are unchanged historical baseline, not new-plan findings.

### Final rights-preflight prerequisite

The current GAP LEDGER explicitly records the actual final public-content preflight failure: exit 2 with `rights-digest`, identifying four pre-existing stale rows for `tests/mvs/test_mvs.c`, `tests/mvs/test_mvs_qualification.py`, `tests/tools/check_runtime_storage.py`, and `tests/tools/test_check_runtime_storage.py`; it also records that their source bytes stayed unchanged during planning. Task 3 owns `docs/rights-inventory.md` and requires refreshing each row from the actual committed matching blob and immutable source/last-change revision, retaining affirmative license/provenance. It confines the two storage-checker files to row refresh and excludes their source from runtime ownership. It also requires an affirmative MIT provenance row for the new `tests/mvs/qualification_failure_driver.c`, without altering scanner classification, exemptions, third-party rows, or history allowlists. The final public-content/history gate remains scheduled after those refreshes. This satisfies the plan ownership and evidence prerequisite; the gate has not been rerun and no rights repair or pass is claimed here.

The first review’s broader checks remain valid: all four phase requirements retain owners, 05-30 does not claim phase or `GAME-02` completion, the dependency graph remains acyclic with only 05-30 ready, 05-27’s halted receipt is not relabeled, and 05-28/05-13 require the accepted downstream branch. Current plan structure, locked decisions, resolved planning questions, and source/privacy boundaries remain consistent.

### Resolved finding history

```yaml
resolved_findings:
  - prior_severity: blocker
    dimension: task_completeness
    required_property: "Every MVS CTest registered by the plan is included in the exact SDK lane inventory and its regression."
    resolution_evidence: "05-30 owns both inventory consumers, specifies the exact ten-name update and omitted-new-case negative mutation, and schedules matrix plus full mvs_ verification."
  - prior_severity: blocker
    dimension: verification_derivation
    required_property: "Every selected native guest-invocation attempt consumes C47 independently of completed-main-instruction progress."
    resolution_evidence: "05-30 explicitly counts immediate zero-instruction and uncertain native attempts as C47; only proven zero-call pre-entry refusal with not_started stays C46. The receipt state is independent of guest_executed and has three named synthetic controls."
```

Plans verified. The next GSD step remains the user-controlled execute step; this plan check does not execute it.
