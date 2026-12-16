# Phase 05: Selected MVS Boot - Discussion Log

> **Human audit trail only.** Downstream research, planning and execution use
> 05-CONTEXT.md. This log preserves alternatives and delegated judgment.

**Date:** 2026-10-16
**Areas:** CPU capability growth; implementation slices; headless/frontend workflow.

## User Direction

The initial prompt offered these three areas. The user selected all, requested
specialist breadth/depth, reputable primary sources, an adversarial pass and a
coherent recommendation set, and said to auto-follow the recommendations.
Accordingly, the agent made the discussion choices under that delegation rather
than presenting repeated single-choice questions. No individual technical option
below is represented as an explicit user selection. The named pause before
planning remains in force.

## CPU Capability Growth

| Option | Benefit | Cost or failure mode | Disposition |
|--------|---------|----------------------|-------------|
| Patch each encountered encoding | Small immediate diff | Fragmented modes/flags/timing; can mistake a board fault for a CPU gap | Appropriate only for an isolated diagnosed gap |
| Trace-led coherent instruction/addressing subsets | Reusable correctness and focused regression coverage | Can overgrow decode scope unless legal forms are explicit | Adopted recommendation |
| Complete ISA conformance before boot | Broad CPU coverage | Delays the phase and still leaves board integration unproved | Deferred |
| Replace the CPU | Potential existing coverage | Changes the owned-core contract, state/timing integration and dependency/rights surface | Separate architecture decision, not selected |

**Synthesis:** Capture the current first event before assigning a cause. Use
existing subset/tests as the coverage map; repair coherent supported behavior
without requiring every mode or importing a full corpus. Validate architectural
results and bus/exception/timing effects against appropriate sources. External
MAME-derived vectors offer differential checks, not independent hardware truth.

**Confidence:** High in the development direction; low in any specific CPU fix
until the missing fault is observed. A board-only fault or isolated encoding
would narrow the work; a materially larger architecture gap requires a decision.

## Implementation Slices

| Option | Benefit | Cost or failure mode | Disposition |
|--------|---------|----------------------|-------------|
| One frozen boot-to-attract plan | Shows the complete path | Guesses unobserved fixes; couples fault domains and review | Use only if evidence already makes it a small understood tracer |
| A few behavioral slices | Useful executable feedback and reviewable repairs | Later specifics depend on earlier evidence | Adopted recommendation |
| A new plan for every fault | Concrete input to each plan | Recreates repeated planning overhead for routine debugging | Rejected as the default |

**Synthesis:** Reliable first-main-or-sound diagnosis, then evidence-led CPU/board
behavior, then the selected loading/error/frontend and attract/start proof. This
is an order, not a quota, mandatory number of plans or a speculative repair list.
Routine related fixes stay within execution. Preserve installed repeated-failure
escalation and real architecture/scope/security/resource decisions. Focused tests
run during repairs; broader applicable checks run at integration/acceptance.

**Confidence:** High while the first event remains unknown. An immediately
understood first event may make a small end-to-end slice the better plan.

## Headless and Frontend Workflow

| Option | Benefit | Cost or failure mode | Disposition |
|--------|---------|----------------------|-------------|
| Headless diagnosis, actual frontend integration milestones | Precise deterministic faults, reusable public controls | Must retain separate actual loading/callback/frontend proof | Adopted recommendation |
| Frontend-first diagnosis | Exercises the user's path immediately | Host behavior can obscure CPU/device failures | Prefer when evidence implicates the host boundary |
| Separate frontend execution semantics | Host-specific flexibility | Divergent timing, reset, input and acceptance | Rejected |

**Synthesis:** Reuse existing main fault fields and add/test the missing unified
first-event behavior through native and wrapper layers, including a stable source
site and underlying error/status where available. Do not equate a schema with
observed capture. Keep diagnostics bounded, per-instance and private; test
main/sound ordering, serialization, unavailable details and successful-tool/failed-
guest distinctions with original inputs. A BIOS request/entry predicate is a
limited handoff observation, not proof of a rendered title or full GAME-02.

**Confidence:** High in the workflow; medium in the capture gap until focused
end-to-end tests establish what already survives each production path.

## Cross-role Adversarial Conclusions

- Accuracy and product progress both favor source-backed coherent behavior over
  broad permissive fallbacks or a full-conformance detour.
- C architecture and determinism favor the existing per-instance machine and
  private diagnostic seams, without a new public ABI or framework by default.
- Security and licensing favor bounded host-side media handling, original public
  regressions, private derived captures and no new dependency absent concrete value.
- Test and CI cost favor meaningful controls and affected checks, with current
  acceptance evidence retained at the proper boundary rather than every rerun.
- Frontend usability requires actual RetroArch proof and actionable load errors;
  headless success and tool exit codes cannot substitute for the user result.
- Existing security findings, failures and unknown historical causes remain open
  where previously open; this discussion does not waive risks or qualify boot.

## Research and Agent Discretion

Three independent advisory passes covered CPU capability, slice/workflow design,
and runner/frontend behavior. Sources and implementation seams are in the
canonical references of 05-CONTEXT.md. Relevant primary sources included Motorola/
NXP documentation, the pinned SingleStepTests README/license, official MAME and
Libretro documentation and emulator test-suite sources. Transfer the diagnostic
and testing methods; do not transfer unrelated hardware claims or new dependencies.

The independent artifact review identified missing source-site/error detail in
the initial diagnostic decision. That requirement was added to match the existing
development contract; other reviewed scope, evidence and continuity checks were clear.

The planner selects concrete slices and commands. No implementation, private game
observation, frontend launch, phase acceptance or next named workflow occurred.

## Deferred Ideas

Full ISA qualification, CPU replacement, debugger UI and broader platform/media
support are not selected. Existing Phase06/07 boundaries remain unchanged.
