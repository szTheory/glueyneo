## ISSUES FOUND

**Phase:** 07-usable-source-bound-sdk-delivery  
**Plan checked:** 07-09 only; completed plans 07-01 through 07-08 were treated as fixed context.  
**Issues:** 1 blocker, 1 warning

### Coverage and execution review

| Gap / requirement | Coverage | Result |
|---|---|---|
| G-07-1 / DOC-03 | Task 01 adds the contracts route, stale-matrix negative, and failure-propagating local/CI-policy handoff; Task 02 refreshes both save-source identity occurrences from final observations. | Covered |
| G-07-2 / DEL-06 | Task 02 updates the verifier digest and matching ancestor revision, then reruns existing rights and policy gates. | Covered |

The plan structure query is valid: 2 complete tasks, 6 planned files, one serial dependency on 07-08. The 24,000-token estimate is below the 100,000 budget; confidence is low (zero calibration samples), so the task/file counts are the better scope signal. The named command targets and `owned-debug` preset resolve in the repository; `save` is an accepted verifier suite. The plan preserves the published source `d030ad1125610fb80ed829bdb3157e589289b53b` and receipt digest `b045791bbc8f1d21aff548612d05b498105f21f6540ef2fb6151d83a71f199ee`, and correctly derives the new save identity only after the CMake/verifier edits and fresh observations. It uses the existing docs CTest label and CI-policy route, adds no CI lane or scanner exception, leaves the exact-byte-bound `tests/consumers/test_example_docs.py` unchanged, keeps required human checks at zero, and pauses before `$gsd-verify-work 07 --ws cpu-bus-diagnostic-sdk-alpha`. No re-release or whole-suite/GUI recampaign is planned.

### Blocker

**1. [agents_md_compliance] Published planning artifacts do not contain personal machine-specific absolute paths.**

- Plan: 07-09
- Evidence: `execution_context` lines 70–71 use two user-home absolute paths for the workflow and summary template. AGENTS.md prohibits publishing personal absolute paths.
- Example fix (non-binding): Use `$HOME`-based includes or the installed-root placeholder for both references.

### Warning

**1. [security_threat_model] New threat IDs are unique and consistent with the current Phase 07 register.**

- Plan: 07-09
- Evidence: The plan assigns `T-07-27` to the save-matrix identity threat, while the existing `07-SECURITY.md` register already assigns `T-07-27` to rights-row shape/provenance. The plan does not list the security register among task files or explicitly reconcile the duplicate ID.
- Example fix (non-binding): Allocate a new unused ID for the added threat and reconcile the Phase 07 register as part of the execution security disposition.

### Structured Issues

```yaml
issues:
  - plan: "07-09"
    dimension: agents_md_compliance
    severity: blocker
    required_property: "Published planning artifacts do not contain personal machine-specific absolute paths"
    description: "The execution_context at lines 70-71 contains two user-home absolute paths for installed GSD workflow/template files; AGENTS.md prohibits publishing personal absolute paths."
    fix_hint: "Use $HOME-based includes or the installed-root placeholder."
  - plan: "07-09"
    dimension: security_threat_model
    severity: warning
    required_property: "New threat IDs are unique and consistent with the current Phase 07 register"
    description: "07-09 assigns T-07-27 to the save-matrix identity threat, while 07-SECURITY.md already assigns T-07-27 to rights-row shape/provenance; no task reconciles the duplicate."
    fix_hint: "Use an unused threat ID and reconcile the Phase 07 register."
```

### Recommendation

Revise the two noted properties before execution. The gap coverage and repair ordering are otherwise sufficient; no changes to completed plans 07-01 through 07-08 are indicated.
