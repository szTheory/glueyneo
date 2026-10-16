# Phase 05-36 Pre-Capture Review

## TDD RED — prospective snapshot inventory

- **Target:** `test_entry_snapshot_inventory_binds_current_review`
- **Command:** `python3 -I local/qualification/05-36-preflight/test_inventory.py`
- **Expected:** The prospective snapshot inventory includes the current 05-36 review report.
- **Observed:** The current inventory omitted the 05-36 review report; the target unittest failed its assertion (exit 1).
- **Evidence:** The unchanged unittest output and machine-classified record are retained in ignored local qualification evidence. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` (`target_test_failed`); semantic inspection confirmed the target executed and failed on the missing required inventory member.
