## ISSUES FOUND

**Phase:** 05 — Durable MVS backup RAM  
**Plans checked:** 4  
**Scope:** Planning-only review. No runtime or acceptance tests were run.
**Issues:** 0 blocker(s), 4 warning(s), 0 info

### Coverage and checks

| Requirement / contract | Plans | Status |
|---|---|---|
| SAVE-01 — fresh-process guest consumption of committed SRAM | 05-01, 05-02, 05-03, 05-04 | Covered |
| SAVE-02 — nonrewinding receipt and dirty ownership | 05-01, 05-02, 05-03, 05-04 | Covered |
| SAVE-03 — reset, import, replacement, unload, and destruction ownership | 05-01, 05-02, 05-03, 05-04 | Covered |
| SAVE-04 — ordered disk history, fault outcomes, and interruption recovery | 05-01, 05-03, 05-04 | Covered |
| Roadmap success criteria 1–4 | 05-01 through 05-04 | Covered |
| Locked D5-01–19 | 05-01 through 05-04 | 19/19 mapped by the supplied decision-coverage gate; manual review agrees |

`verify.plan-structure` returned valid for all four plans: 10 tasks total (3/2/2/3), each with files, action, verify, and done fields. The `tracer` task type in 05-01 is accepted by the installed validator. Dependencies are serial and acyclic: 05-01 → 05-02 → 05-03 → 05-04, matching four waves. Architectural tiers keep guest state in the core and filesystem work in the reference host. The plans keep Phase 06 frontend policy, Phase 07 distribution/AUD work, private save evidence, and mandatory human UAT out of scope.

The supplied path probe has 16 `not_applicable` CMake/Python rows with zero blockers/warnings; this is not treated as confirmation that those targets exist. New CTest targets are created before use, and existing Python entrypoints are referenced consistently. The supplied failing-direction probe reports all 16 commands `ok` with zero blockers/warnings. All estimate checks are below the 100,000-token budget (36,000 / 28,000 / 29,000 / 21,000); confidence is `low` with zero calibrated samples, so these figures are directional only. Research's residual questions are execution-time filesystem, fixture, and cost measurements explicitly assigned to the plans; no unresolved product preference was found.

### Warnings — properties should hold

**1. [scope_sanity] Each plan stays within the per-plan file-scope target.**
- Plans: 05-01, 05-04
- Evidence: 05-01 lists 12 `files_modified` paths and 05-04 lists 14, above the 10-file warning threshold. Their individual tasks each stay within five files and the estimates are below budget, so this is a scope-management warning rather than a phase-goal blocker.
- Example fix (non-binding): Reduce cross-task file breadth where practical, or retain the bounded per-task ownership rationale when executing these plans.

**2. [task_completeness] Documentation task verification directly checks the documentation contract.**
- Plan: 05-01
- Task: 3
- Evidence: The task changes four native-save/state/ownership documents and acceptance requires the API, envelope, lifecycle, and loss boundaries to agree with implementation, but its only `<verify>` runs `sdk_save_process`; that command is specified as the causal process test and no document assertions are assigned to it.
- Example fix (non-binding): Have the verification path check the named document claims against the implemented API/host contract, or use a focused existing documentation-contract check.

**3. [scope_sanity] Each plan stays within the per-plan file-scope target.**
- Plan: 05-04
- Evidence: 05-04 declares 14 modified paths, above the 10-file warning threshold. Its three tasks each name at most five files.
- Example fix (non-binding): Reduce cross-task file breadth where practical, or retain the bounded per-task ownership rationale when executing this plan.

**4. [task_completeness] Final documentation verification directly checks the measured contract.**
- Plan: 05-04
- Task: 2
- Evidence: The task changes four contract documents and requires them to state actual host stages, identities, bounds, and loss windows, but its only `<verify>` runs `tools/verify_sdk.py --suite save`; the suite's specified acceptance checks are test case sets, assertions, host qualification, and source identity. No document assertions are assigned.
- Example fix (non-binding): Include concrete documentation-contract assertions in the save verification route or in a focused check run by this task.

### Structured Issues

```yaml
issues:
  - plan: "05-01"
    dimension: "scope_sanity"
    severity: "warning"
    required_property: "Each plan stays within the per-plan file-scope target."
    description: "05-01 declares 12 modified paths, above the 10-file warning threshold; its three tasks each name at most five files."
    fix_hint: "Reduce cross-task file breadth where practical, or retain the bounded per-task ownership rationale during execution."
  - plan: "05-01"
    dimension: "task_completeness"
    severity: "warning"
    task: 3
    required_property: "A documentation task's verification fails when its claimed contract is absent or inconsistent."
    description: "Task 3 edits four contract documents and has API/envelope/lifecycle acceptance criteria, but verifies only with the causal sdk_save_process CTest; no documentation assertion is specified."
    fix_hint: "Check the named document claims against implementation in the task's verification path."
  - plan: "05-04"
    dimension: "scope_sanity"
    severity: "warning"
    required_property: "Each plan stays within the per-plan file-scope target."
    description: "05-04 declares 14 modified paths, above the 10-file warning threshold; its three tasks each name at most five files."
    fix_hint: "Reduce cross-task file breadth where practical, or retain the bounded per-task ownership rationale during execution."
  - plan: "05-04"
    dimension: "task_completeness"
    severity: "warning"
    task: 2
    required_property: "A documentation task's verification fails when its claimed contract is absent or inconsistent."
    description: "Task 2 edits four contract documents and requires measured host/support/loss claims, but verifies only with --suite save; the planned suite's acceptance checks do not specify document assertions."
    fix_hint: "Check the named document claims against implementation in the task's verification path."
```

### Recommendation

0 blocker(s), 4 warning(s) require revision. SAVE-01–04 and D5-01–19 coverage is otherwise complete.

### Plan content hashes

SHA-256 at review time:

| Plan | SHA-256 |
|---|---|
| 05-01-PLAN.md | `f971395d6595505157142264e9d28151acf38c972736943e7f8b8e1f6d887e8a` |
| 05-02-PLAN.md | `3af7ece6195552a278ffd100f5713da2c0c36858654bce491a1e187cbe7391be` |
| 05-03-PLAN.md | `78c2898cc14c4007411069320ed963938f8e69f45e549112ec35991c22a7a0ab` |
| 05-04-PLAN.md | `9c277087d2fb43cbf9c5b2da39f8fbcb05d6d915442bc876266efdd3b8b77` |
