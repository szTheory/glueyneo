# Discussion and decision method

Current user preferences, clarified 2026-10-01. Apply these to each GSD discussion
and substantive decision. Adapt the analysis to the phase and evidence available.

## Workflow and model control

- Pause after each named GSD step: initialization, discuss, plan, execute,
  verify and shipping; also pause before a new phase or milestone.
- State what finished, what remains, and the proposed next step. Let the user
  continue and choose the model before starting that step.
- Do routine work autonomously inside the approved step. A workflow pause is
  not a request to seek permission for every tool call or implementation detail.
- Keep automatic advancement off unless the user explicitly enables it for a
  specified run. Inherit the user-selected session model; do not assume the
  expensive kickoff model should be used throughout the project.

## Breadth, depth and synthesis

For each meaningful decision:

1. State the project goal, decision, constraints, existing commitments and
   evidence gaps. Separate established behavior from proposals.
2. Fan out across the relevant stakeholder and technical roles. For Glueyneo,
   these can include emulator/hardware accuracy, C architecture and ABI,
   memory and host safety, timing/determinism, state and persistence,
   integration/frontend consumers, testing and independent oracles,
   portability/build/release operations, performance, maintainability,
   licensing/supply chain, and product/documentation usability.
3. Examine viable options in depth: pros, cons, concrete examples, tradeoffs,
   failure modes, patterns, antipatterns, best practices, footguns and lessons
   from relevant products and ecosystems. Use independent subagents when they
   add useful perspectives; scope roles to the actual decision.
4. Research online when useful or needed to verify claims. Prefer primary
   documentation, exact revisions and reproducible evidence. Explain transfer
   limits when borrowing lessons from other languages or ecosystems.
5. Run an adversarial pass: challenge assumptions, look for counterexamples,
   hidden costs, trust boundaries, compatibility traps and operational failure.
6. Reconcile conflicts among roles into one coherent recommendation per
   decision, aligned with the project goals. Include the rationale, strongest
   alternative, rejected options, risks, confidence, validation needed and the
   evidence that would change the recommendation. Do not manufacture certainty.
7. Present the decision set together, using a compact comparison matrix when
   helpful. Surface unresolved choices for the user, then pause at the workflow
   boundary instead of automatically launching planning or execution.

For UI/UX work, add relevant design/accessibility roles and examine existing
conventions, least surprise, interaction patterns, consistency, visual hierarchy
and usability. Select rendering, 2D/3D graphics, audio or other specialties only
when the current scope needs them.

## Dependency preference

The user's default is: **another copy and paste can be better than another
dependency**. Favor small, flat dependency trees and concrete code over an
abstraction or package that brings unrelated functionality.

Compare local implementation, a small audited copied/vendored subset, and a
dependency. Count the entire transitive tree, security and update exposure,
build/portability cost, API fit, ownership, testing, license/provenance duties
and long-term maintenance. A dependency is appropriate when its concrete value
justifies those costs. Copied code still needs clear ownership, retained notices,
source identity, applicable tests and an update strategy.

## Evidence-first delivery and bounded repair

- Reach the first useful executable emulator result early. Governance scripts,
  audit dashboards and evidence plumbing must stay proportional to the failure
  they prevent; they do not replace a guest that actually runs.
- Use resource caps for work actually performed, not executor correction counts
  or orchestration retries. Record active effort and code churn from failed and
  reverted work. Do not add a substantive-attempt counter that a tooling halt
  can consume.
- Reserve room inside the approved budget for independent review, targeted
  fixes, regression tests and re-review. A reproducible finding triggers repair
  when it fits the agreed scope and budget. If a resource threshold prevents a
  required fix, pause with the finding open and replan; the threshold alone does
  not establish that the core is defective. Never turn a review finding into an
  automatic pass.
- Behavioral sign-offs name their scope, revision, command and actual test
  counts. A document-only audit may reconcile prior evidence, but it must not
  imply fresh execution. For C undefined-behavior risks, pair UBSan with small
  boundary cases that assert the intended architectural result; exhaustive
  operand enumeration is unnecessary when boundary vectors cover the fault.
- Add fuzz targets when the project has useful hostile-input surfaces such as
  media, state or public call-sequence parsers. Keep C warnings target-scoped,
  disable compiler extensions on owned C targets, and introduce presets/CI
  lanes as configurations become real. When hosted CI exists, use one local
  CI entrypoint and check its workflow parity. Add content scanning before
  public artifacts, and state the scanner's known blind spots.

## Shift-left verification and minimal human handoff

Default to zero human UAT when deterministic evidence can establish the
acceptance criteria. For each phase, map each observable claim to the earliest
useful check: boundary/unit tests, public API or module-seam tests, integration
and headless end-to-end tests, then package/startup smoke tests. Add regression
tests for reproducible defects and run relevant checks against the exact current
revision during execution or verification. A green command is evidence only
when its assertions directly cover the claim and its input, configuration,
oracle, denominator and revision are recorded.

When an acceptance check matches exact wording in a planning document, treat
that wording as an interface. Before changing it, locate and reconcile every
validator, regression test, README instruction and workflow route that consumes
it. Run those affected checks against the changed document revision; a test
that passed before a prose edit does not validate the new revision.

Describe automated acceptance in plans before implementation and in SUMMARY
`coverage` entries after execution. Keep coverage YAML in the installed
classifier's supported form and run `gsd_run query uat.classify-coverage` before
phase verification; normalize formatting errors without changing historical
evidence. Keep current-revision machine evidence separate from historical
receipts and from hardware truth. An unavailable
oracle, physical measurement, private credential/account, legal right, external
approval or genuinely subjective judgment remains `unknown`, `blocked` or
human-needed as appropriate; never convert it to a pass to avoid a handoff.
State the narrow unresolved claim and concrete evidence needed, then continue
independent work.

Add a check to local CI or hosted CI only when it prevents a recurring class of
fault or materially improves repeatability. Prefer one local entrypoint shared
with CI; avoid duplicate lanes and disproportionate runner cost. Preserve cold
build/package/startup paths where they catch distinct failures, and measure
critical path and runner-minutes before expanding CI.

During verify-work, auto-resolve a UAT row only from passing deterministic
evidence that directly covers it at the current relevant source identity. Do
not ask the user to confirm machine-observable results already established by
that evidence. Treat a completed UAT as closed for its covered source and
acceptance scope: do not restart it on a later verify-work call unless relevant
source files or acceptance criteria changed after its recorded revision. When
they do change, rerun only affected checks and preserve prior results. Hand off
only residual human-only checks or true blockers.

Before presenting a UAT checkpoint, classify the claim against current local
and CI evidence. If a deterministic test already covers it, record that result
as automated without asking for confirmation. If a machine-observable claim
has no adequate test, make the smallest useful unit, seam, integration, or
headless smoke check part of the plan and run it before handing the claim to a
person. Prefer adding recurring checks to the existing CI/local entrypoint;
add a CI lane only when it catches a distinct recurring fault at reasonable
runner cost. Keep commercial inputs and derived data local, test public paths
with synthetic fixtures, and make local private qualification report generic
machine outcomes. A missing input or unavailable app remains blocked/unknown;
do not repeat an unchanged attempt or relabel its result as passed. Reopen the
same checkpoint only after its relevant implementation, input, environment,
or acceptance contract changes.

Checkpoint pre-flight (added 2026-10-10 after a verify-work run handed the user
a check the agent could run itself). Before rendering any UAT checkpoint:

1. Try the automated route in the current runtime first. An "unavailable" or
   "blocked" result recorded by an earlier runtime, sandbox or launch context
   describes that context only; re-test it once here before inheriting it.
   On this project's macOS host, an agent shell in the logged-in session can
   launch pinned RetroArch, so the frontend lane is agent-runnable:
   `python3 tools/verify_playable.py --retroarch /Applications/RetroArch.app --clean`,
   then `--record-frontend-evidence` and `--check-docs`. Clean up leftover
   RetroArch processes before and after each launch.
2. If the automated route fails, diagnose and fix it as repository work in the
   same run when the cause is a repository defect; add the cheapest recurring
   guard for that fault class (configure-time or existing package/test
   entrypoint before a new CI lane).
3. Present a checkpoint only for what remains: a decision that belongs to the
   user (risk acceptance, scope, priorities), an unavailable credential or
   physical input, or a genuinely subjective judgment. Never ask the user to
   confirm a result the agent already measured, and never present a
   machine-observable claim before step 1 has been tried.
4. Review and security findings are routed by policy, not by a checkpoint
   (added 2026-10-11 after a verify-work run asked the user whether a residual
   review warning was "fixed or dispositioned"). Read the answer from the
   disposition record and the gates (`tools/verify_playable.py --check-docs`
   fails when any `04-REVIEW*.md` finding lacks a record row;
   `check_security_register.py --require-closed`). A reproducible Critical or
   Warning that fits phase scope is gap work: record the UAT row as an
   automated issue and route it to the bounded gap plan. Only a proposal *not*
   to fix such a finding (risk acceptance or deferral of a Critical/Warning)
   goes to the user. Info findings may be dispositioned `deferred` by the agent,
   with the reason in the record.
5. A runtime permission denial is not a verification result (added 2026-10-12
   after the user had to run `--record-frontend-evidence` by hand during the
   history scrub). Run tracked-file writers such as `--record-frontend-evidence`,
   `--history-allowlist write` and receipt commits as a single plain command
   from an explicit absolute worktree root. Do not chain them with `cd`,
   `git status`, `git diff` or log queries, and check that the target worktree
   is the one the evidence belongs to. If the safety check still denies the
   command, do not work around it. Hand the user that one command as
   `! <command>`, say which files it writes, and keep doing independent
   work. New repository tooling should write tracked evidence in the same
   command that produced and checked it, so that no separate write step is
   left to be denied.

Write each UAT row as a check whose outcome a command decides, naming the
command and the expected result, so a later verify-work resolves it without
asking. A criterion like "fixed or dispositioned" must name the record and the
controlled states that satisfy it.

Review-round convergence. A gap plan that repairs review findings carries its
own focused review of the repair diff and the regression tests for each
finding, in the same execute run, before the next named GSD step. The next
`/gsd-code-review` round is scoped to the repair diff only. When that round
reports only Info findings, or Warnings that are not regressions from the
repair and do not weaken an evidence, security or release gate, record them
(`open` or `deferred` with reason) and close the loop. Do not start another
repair round for them in the same phase; they go to the backlog. Criticals,
repair regressions and gate-weakening Warnings still block.

This preference does not remove the separate pause after each named GSD step
for review and model selection. In the installed OpenGSD configuration,
`workflow.human_verify_mode` controls checkpoint timing (`mid-flight` or
`end-of-phase`); it is not an off switch for verification. Keep the current
end-of-phase setting and satisfy the preference through evidence and coverage,
not by disabling a gate or relabeling an unknown as passed. Check command
support against the installed GSD runtime when workflow prose and the CLI
disagree; record the supported validation path instead of repeating a rejected
flag.

## Phase-verification freshness and bounded gap closure

### Phase closeout batch and default execution pace

Treat a phase as one delivery unit. Dependency waves are scheduling details
inside one `$gsd-execute-phase` run; do not invoke the executor once per wave
unless the user requests a checkpoint. Before creating a gap plan, freeze the
current revision and finish the applicable phase evidence batch: whole-phase
verification, independent code review, security audit, validation/Nyquist
coverage, and integration checks that the phase requires. Reconcile those
outputs into one gap ledger before planning. An audit already required by the
phase must not be deferred until after its repair plan, where it can create a
serial chain of newly discovered gaps.

Create one bounded gap plan containing every actionable repository finding in
that ledger, with the implementation, regression, evidence-map, documentation,
and review work that can be completed together. Run preflight commands before
planning so stale fixtures, test wrappers, command paths, and denominators are
known inputs rather than surprises during closeout. Reserve a task in the same
plan for reviewing the changed code and rerunning only checks affected by that
review. Execute all planned waves in one `$gsd-execute-phase --gaps-only` run.
Do not split one source-of-truth reconciliation across successive plans or
rerun planning against an unchanged report.

After execution, run one current-revision closeout batch and compare it with
the frozen gap ledger. If a new in-scope defect was introduced by the repair,
fix it within the active plan/run when feasible and rerun the affected checks.
If a fresh audit instead leaves only external, physical, or user-directed
blockers, keep them open, keep the phase blocked, and stop gap planning; do not
manufacture another plan to restate the same blocker. Continue unrelated work
only when the roadmap and verified technical dependencies allow it. This
changes execution pacing, not evidence thresholds, risk disposition, or phase
acceptance.

`$gsd-verify-work` closes UAT; it does not perform the whole-phase goal
verification. A `gaps_found` phase report is a verdict about the inputs it
covered, not a standing instruction to create another `--gaps` plan. After a
repair plan changes covered evidence, obtain one fresh whole-phase verifier
report before planning further repair. Reconcile each old finding against the
new report and current evidence first.

The Phase 01 incident was rechecked on installed OpenGSD 1.15.0 and the routing defect persists:
`query verification.status` returns `gaps_found` before checking whether its
fingerprint is stale, and the no-runnable-plans branch of `$gsd-execute-phase`
can treat any existing non-`missing` report plus an incomplete roadmap as a
record that the verification gates already ran and resume at roadmap update,
skipping a fresh phase-goal assessment. In this state, neither command is a
reliable way to refresh a failed report. Use the `gsd-verifier` phase-goal
contract directly once, with all current phase plans/summaries and current implementation
evidence, then read the newly written report and status. Do not edit status or
fingerprints to force a route. The dated reproduction and exact observed
outputs are in [preparation evidence](preparation/2026-10-04-gsd-verification-loop.md).

Only a fresh report may authorize more gap planning. For each remaining gap,
classify it as (1) an actionable in-scope repository change, (2) external or
physical evidence unavailable in this environment, (3) an explicit deferral or
scope mismatch, or (4) a verifier/tooling defect. Make at most one bounded
repair plan for actionable gaps, with direct acceptance evidence and a clear
stop condition. If the same gap and evidence recur without a material change,
do not create another plan or repeat the same search: preserve the blocker and
state the single concrete evidence or decision needed. Keep independent
automation moving, and hand off only that irreducible item. Recheck this
workaround after a GSD runtime upgrade and remove it only when the installed
router demonstrably refreshes stale `gaps_found` reports and never skips a
required verifier pass.

After a bounded repair, compare the new verifier report with the old one and
close only findings supported by changed current evidence. Audit exact-text
consumers when canonical docs change: update the affected validator contract,
its regression test, and user-facing command route together, then rerun only
those affected checks. Keep administrative state and handoff notes aligned with
the verifier's actual next action so a context reset cannot replay a completed
step.

### Forward progress while a phase is blocked

An external, physical, or user-directed acceptance blocker does not clear with
time and does not justify another gap plan when no repository defect remains.
Keep that phase's status and claims blocked, then inspect the next useful
roadmap work for concrete technical dependencies on the blocked evidence. If
the next implementation consumes already-verified artifacts and the blocker is
only an acceptance/signoff gate, record that distinction explicitly in the
roadmap before proceeding. Preserve the unresolved evidence and risk rows, plan
the independent vertical slice with its own current-revision tests and review,
and never let downstream work retroactively pass the earlier phase. Stop only
when the missing evidence is a real implementation prerequisite, the remaining
work would violate a user-directed risk boundary, or the user has explicitly
reserved the next decision.

If aligning STATE or a handoff changes its verifier-time fingerprint after the
report is written, retain the report as the point-in-time verdict and proceed
to its bounded finding. Do not repeat the whole-phase verifier just to hash
administrative continuity edits; rerun it after the planned repair changes
acceptance-relevant evidence.

## Carry-forward lessons from Phase 05 recovery

Recorded 2026-10-15 while Phase05 remains incomplete. These rules apply the
existing evidence and autonomy policy; the approved34 gates, observation budget
and named workflow pauses remain in force.

- **Report emulator progress separately from process progress.** State the new
  guest behavior or diagnostic evidence, the remaining blocker and the next
  discriminator. Test counts, completed plans and control-script changes do
  not establish that the game runs. The33 halt spent99 minutes with zero
  selected calls; count that cost when judging the development approach.
- **Check cheap prerequisites and the actual handoff first.** Before long gate
  runs or substantial helper work, establish available inputs, a usable entry,
  the native ready set and how every required actor receives control. A parent
  cannot act midway through a child task while its workflow requires waiting;
  use an explicit supported return/resume boundary. Complete machine-only
  handoffs autonomously inside the authorized step.
- **Capture evidence when it becomes trustworthy.** Retain an independent
  coordinator digest at entry creation and deliver it explicitly on resume.
  Missing historical evidence stays UNKNOWN. A prospective current-only entry
  can support future observations without authenticating the old bytes; preserve
  the old result and carried accounting. Do not ask for checksums never captured.
- **Test the meaning of success.** Keep the smallest regression that would catch
  the real false positive: ignored input plus timer-driven transfer must not
  prove accepted input, and substituted executable bytes must not pass freshness
  because their pathname or timestamp is unchanged. Match the claim to what its
  source and negative control establish.
- **Keep the repair and its evidence together.** Reuse the existing runner and
  controls; add machinery only for a demonstrated fault or concrete requirement.
  Declare the implementation, generated identities, rights and review work
  together. Evaluate conditional file sets and atomic consequences before plan
  approval, rather than discovering an administrative split during execution.
  Repair in-scope findings and re-review within the authorized run.
- **Give each verification run a reason.** Start with the reproducer and affected
  checks; perform the required broad gates at their approved boundary. Reuse a
  receipt only when its covered code, inputs, tools and relevant configuration
  still match. Administrative continuity edits alone do not justify another
  whole-phase assessment. A repeated blocker needs changed evidence, a concrete
  repair or an explicit scope decision; an unchanged replan is not progress.

Evidence: [33 halt](workstreams/first-playable-game/phases/05-selected-mvs-boot/05-33-SUMMARY.md),
[14 closeout review](workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-CLOSEOUT-REVIEW.md),
and [34 plan check](workstreams/first-playable-game/phases/05-selected-mvs-boot/05-34-CHECK.md).
The prospective recovery design in34 is reviewed planning, not executed evidence.

### Qualification publication and same-run recovery

Recorded 2026-10-16 after the33..37 qualification loop. Complete applicable
source, control and full-diff review, including same-run fixes and affected
tests, before finalizing the complete report, independent acceptance/capture,
publication and pin. Review after publication checks the actual receipts and
closure; it must not defer an already-required source review until that point.

A pre-observation helper defect within the approved scope follows
fix → affected tests → focused independent review → fresh acceptance inside
the authorized run. Pin immutability preserves the old publication's identity;
it does not prohibit a fresh replacement or require another generic plan or
human permission for an already-authorized repair. A changed covered byte
invalidates reuse of the old acceptance and pin. Preserve the failed helper,
report, entry, sidecars, capture, pin and receipts unchanged.

Before replacing an unused failed publication, check the existing production
lifecycle records for zero reservations, attempts and native calls, including
concurrent observers. Archive its exact bytes and identities, retire its entry
for calls, then create a distinct publication only after current tests/review
and fresh independent acceptance. Bind its capture and pin to those new bytes;
never overwrite or reuse the old pin. If any attempt occurred or the history is
uncertain, carry the spent slot and stop automatic replay. Preserve every
shared budget, failure predicate and acceptance gate.

This recovery rule does not make halted plans ready, spend a selected call,
or authorize crossing a named workflow pause. When native routing has no ready
owner, report that concrete routing dependency separately from helper repair;
do not label tooling tests as game progress or restart whole-phase audits for
administrative fingerprints.

## Decision namespaces

Use stable prefixes in cross-document references: `PROJECT-D-##` for current
project decisions, `PREP-D-##` for the dated preparation register, `P01-C-##`
for Phase 1 context decisions, and `P01-R-##` for Phase 1 research decisions.
Keep immutable historical receipts intact; add a crosswalk or supersession note
when an old local identifier remains relevant.

## Reusable discussion prompt

> For each decision in this phase, fan out broadly and deeply across the
> stakeholder and specialist roles relevant to Glueyneo and this scope.
> Compare viable options with pros, cons, tradeoffs, examples, patterns,
> antipatterns, best practices, footguns and lessons from other systems.
> Research primary sources and relevant ecosystems where it improves the
> decision. Challenge the options adversarially, reconcile competing concerns,
> and synthesize one clear recommendation per decision with assumptions,
> confidence, risks and validation needs. Favor small, flat dependency trees;
> justify any dependency against an understandable local or copied alternative.
> Keep recommendations coherent with our current project goals and contracts.
> Present the recommendations and unresolved choices, then pause before the
> next GSD step so I can review and change models.
