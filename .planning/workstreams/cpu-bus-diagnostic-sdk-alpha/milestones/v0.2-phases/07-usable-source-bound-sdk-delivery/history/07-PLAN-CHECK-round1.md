# Phase 07 Plan Check

**Phase:** Usable source-bound SDK delivery
**Plans checked:** 07-01 through 07-07
**Verdict:** ISSUES FOUND — 2 blockers, 1 warning, 1 advisory

## Coverage and structural checks

The roadmap goal and all four requirements (EVID-06, BUILD-05, DOC-03,
DEL-06) map to executable tasks and plan `requirements` fields. D7-01–20 are
covered without a detected scope reduction or deferred-idea leak. All seven
plans pass `verify.plan-structure`; task counts are 2–3 each. Dependencies are
acyclic and waves match. Architectural responsibility assignments, key links,
test creation dependencies, stated failure directions, and same-wave mutable
resource use are coherent. No REVIEWS.md is present. Research-resolution check
is not applicable (no `## Open Questions` section); Nyquist is truthfully draft
and pending execution.

The supplied path probe is `not_applicable` for all 16 commands, so it provides
no path-resolution pass. The supplied failing-direction probe is `ok` for all
16 commands. Commands are checkout-root-relative; new command targets are
created by their owning tasks before use. CTest selections use
`--no-tests=error`; planned case inventories and positive denominators are
specified. No runtime tests, builds, or release operations were run during this
review.

Calibrated estimates (budget 100,000 tokens; confidence low, sample_count 0):
07-01 34k, 07-02 44k, 07-03 24k, 07-04 33k, 07-05 27k, 07-06 41k,
07-07 32k. None is over budget; low confidence means these estimates are not
project-calibrated.

## Issues

### Blockers

1. **[dependency_correctness] A delayed delivery task must have a supported route that can run after verification without blocking that verification.**
   - Plan/task: 07-07, Task 2.
   - Evidence: Task 2 is `type="auto"` in the last plan executed by
     `$gsd-execute-phase`, but its `<precondition>` requires the user to have
     continued through both execute and verify boundaries. The installed
     executor treats an unmet precondition as a `blocking-human` checkpoint;
     without completing this plan, execute-phase cannot reach its verifier.
     The installed `$gsd-ship` preflight permits shipping only when phase
     verification is `passed`, while the roadmap goal and DEL-06 require the
     actual downloaded delivery receipt before a truthful pass. Thus the
     specified readiness → verify → ship → receipt route has a cycle, and the
     plan does not define a supported resume point for Task 2.
   - Example fix (non-binding): Restructure the plan/workflow so readiness can
     be verified, the protected delivery can run through a supported later
     step, and DEL-06 is re-verified only after the actual receipt exists.

2. **[scope_sanity] A plan must remain below the 15-file modification blocker threshold.**
   - Plan: 07-06.
   - Evidence: `files_modified` contains 15 distinct paths across archive
     closure, rights/provenance, evidence inventory, CI routing, and public
     content work. The 41k estimate is below the 100k budget but has low
     confidence (zero completed-plan actuals); the file threshold is met
     independently.
   - Example fix (non-binding): Split the plan while preserving the requirement
     and dependency coverage.

### Warning

1. **[task_completeness] Every task's declared files must include files its action directs it to modify.**
   - Plan/task: 07-06, Task 3.
   - Evidence: The action directs adding archive/manifest boundary coverage to
     `tests/consumers/test_release_consumer.py` and
     `tests/workflow/test_public_content.py`; neither path is in Task 3's
     `<files>` list. They appear in the plan-level list and are assigned to
     Tasks 1 and 2, so this is an ownership/scope mismatch rather than an
     unplanned phase artifact.
   - Example fix (non-binding): Put those edits in their owning tasks or declare
     them in Task 3's file set.

### Advisory

1. **[agents_md_compliance] Shared planning instructions should not expose a workstation-specific absolute path.**
   - Plans: 07-01 through 07-07.
   - Evidence: Each plan's `<execution_context>` contains two absolute
     home-rooted GSD include paths. The current curated source/repository
     allowlists exclude `.planning`, and Task 07-07 requires the isolated
     sanitized-source route, so no leakage into the planned SDK archive was
     identified. The references remain workstation-specific if these plans are
     shared or published directly.
   - Example fix (non-binding): Use the installed workflow's portable home
     alias for those includes.

## Structured issues

```yaml
issues:
  - plan: "07-07"
    task: 2
    dimension: dependency_correctness
    severity: blocker
    required_property: "The protected delivery task must be reachable after verification without being a prerequisite for the verification that unlocks shipping"
    description: "The auto task is run during execute-phase but its precondition requires the later verify boundary; an unmet precondition blocks the plan, and gsd-ship requires verification=passed while DEL-06 requires this task's actual receipt. No supported deferred-task/resume route is specified."
    fix_hint: "Provide a supported later-step resume route and post-delivery DEL-06 verification while keeping the phase incomplete until the receipt passes."
  - plan: "07-06"
    dimension: scope_sanity
    severity: blocker
    required_property: "Each plan remains below the 15-file modification blocker threshold"
    description: "The plan declares 15 distinct files_modified paths; this reaches the configured blocker threshold despite its 41k low-confidence estimate being below budget."
    fix_hint: "Split the plan into reviewable slices while preserving coverage and dependencies."
  - plan: "07-06"
    task: 3
    dimension: task_completeness
    severity: warning
    required_property: "Every task's declared files include files its action directs it to modify"
    description: "Task 3 directs edits to tests/consumers/test_release_consumer.py and tests/workflow/test_public_content.py, absent from its <files> list and assigned to earlier tasks."
    fix_hint: "Move these edits to the tasks that own those files or declare the paths in Task 3."
  - plan: "07-01..07-07"
    dimension: agents_md_compliance
    severity: info
    required_property: "Shared planning instructions should not expose workstation-specific absolute paths"
    description: "Each plan contains two absolute home-rooted GSD include paths. The planned sanitized public-source allowlist excludes .planning, so this is an advisory portability/privacy concern rather than a planned SDK archive leak."
    fix_hint: "Use a portable home alias if the planning files are shared or published directly."
```

**Recommendation:** Revise the two blockers and the task-file warning before
execution. The path advisory does not independently require a revision.
