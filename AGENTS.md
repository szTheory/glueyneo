# Glueyneo working rules

Glueyneo is a portable C Neo Geo MVS/AES emulation core. Phase 01 accepted the owned C17 backend for its bounded diagnostic subset; no broad hardware/platform compatibility is qualified yet. Begin with .planning/PROJECT.md and the active GSD workstream's STATE.md, REQUIREMENTS.md and ROADMAP.md under `.planning/workstreams/<name>/` (or the root `.planning/` files in flat mode). Use .planning/preparation/README.md to find dated evidence and DECISIONS.md for decision provenance; current canonical documents own active scope. Do not treat proposed designs or historical sibling-project receipts as implemented behavior.

Planning is a nested private Git repository at `.planning/`, ignored by this public tree; run
`.planning/sync.sh` to commit and push it.

## Engineering

- Give disposable output a per-task temporary directory. Before pausing or finishing, close task-owned test processes, keep required evidence, and remove obsolete scratch files, test reports, traces, caches created for the task, and disposable resources. Verify cleanup. Preserve user files, active services, and shared caches. Apply this across projects and sessions.
- Keep owned runtime code and selected runtime dependencies in C by default. The user approved a narrow exception for evaluating/admitting the C++14 `ymfm` YM2610 dependency in `first-playable-game`, behind a private C interface and subject to source/state, isolation, deterministic timing and build evidence. Prefer C for future replacements without making a rewrite a milestone prerequisite. C17, target-based CMake, CTest and a small pinned Unity dependency remain initial defaults; prove actual platform support.
- Keep the native core independent of frontend, filesystem, audio device, graphics API, network, secrets and wall clock. Use opaque per-instance state and explicit ownership, buffers, errors and deterministic time.
- Audit reused CPU/audio code for every mutable global, callback, initialization race and state field. A context API alone does not establish reentrancy. Keep third-party changes small, pinned, licensed and documented.
- Prefer small, flat dependency trees. For small, understandable functionality, another audited copy or local implementation can be better than another dependency. Add a dependency when its concrete correctness or maintenance value justifies its full transitive tree; retain licenses, provenance and an update/ownership plan for copied code too.
- Prefer simple concrete modules, defined integer behavior, explicit byte order and checked resource limits. Hardware comments should explain evidence and timing. Avoid speculative frameworks and optimizations without representative profiles.
- Distinguish emulated hardware time from host pacing. Preserve original hardware behavior, including slowdown, unless an option explicitly describes a deviation.
- Keep durable saves, emulator snapshots, replay compatibility and public ABI versions separate. Test actual continuation and instance isolation before making those claims.
- For automated frontend qualification, prefer deterministic simulated input and process-local commands when they preserve the claim being tested. Use OS Accessibility and foreground input only when no equivalent path is established; recurring permission changes are not a routine test prerequisite.
- Before any command or test that may run for a meaningful time or occupy the shared computer, sanity-check its expected critical path, inspect existing timings/evidence, and look for safe repeated-work reductions first. Use a narrow timed slice when the dominant cost is unclear; label estimates separately from measurements. Keep fast development feedback distinct from full acceptance, and preserve the frozen inputs, thresholds, identities, and evidence requirements when optimizing.

## Evidence and documentation

- Use primary sources where available. Record exact references, revision/date, supported claim, uncertainty and test-oracle ancestry. A reference emulator's output is not automatically hardware truth.
- Pair a behavioral change with appropriate automated evidence and documentation in the same PR. Use compiled examples, real consumer tests, meaningful boundary tests, properties and fuzz regressions. Keep test cost proportional to fault value.
- Record unsupported/skipped/unknown outcomes explicitly and preserve failed results. Rerun development tests to diagnose a failure or verify a repair; do not discard failures, update goldens or relax acceptance criteria merely to get green CI. Explain intentional baseline changes.
- Keep release and performance claims tied to exact code, dependency, configuration and input identities. Proposed numbers remain targets until measured.
- Keep one current contract per topic. Preserve dated preparation as provenance with supersession links. Update stale instructions and examples when behavior changes.

## Delivery and autonomy

- Use OpenGSD @opengsd/gsd-core and its installed workflow/schema. Preserve .planning/preparation during initialization. Keep a detailed current milestone, outlined next milestone and revisable longer horizon.
- Pause between named GSD workflow steps, including initialization, discuss, plan, execute, verify and shipping, and before advancing to another phase or milestone. Summarize the result and proposed next step, then let the user continue and change models. Do not auto-chain steps unless explicitly authorized for that run.
- At each GSD workflow boundary, identify the exact phase and plan just completed, state whether the phase itself is complete, and give the concrete next GSD command derived from current state and verification. Prefer that command over a generic router when the destination is known; do not start the next step before the user continues.
- Before ending a workflow step, follow `.planning/METHODOLOGY.md#workflow-handoffs`: save and check everything a fresh chat needs, explicitly say whether context can be cleared, and explain the next command in plain language.
- For Codex GSD operations that commit files, follow `.planning/METHODOLOGY.md#codex-git-metadata-access`: use a narrowly scoped per-command escalation on the first authorized writer call; do not retry a plain call after `staging_failed` or widen machine-wide access.
- Apply .planning/METHODOLOGY.md to each discussion and substantive decision: adapt the user's breadth/depth role analysis, adversarial review and synthesized recommendations to the actual project context.
- The user authorizes subagent work, routine PRs, qualifying merges and automated releases within the selected step. Use clear file ownership and integrate independent work without reverting others. Follow through within that step without repeated approval requests for already authorized actions; respect the workflow pauses above.
- For lightweight delegated work in Codex, prefer GPT-6 Luna (gpt-6-luna) with extra-high (xhigh) reasoning effort for cost efficiency. Reserve stronger-model synthesis or review for consequential tradeoffs.
- Inside an authorized development step, reproduce defects, fix in-scope runtime/test/harness code, add regressions, rerun deterministic checks and review the repair. Bound work by time, tokens, host resources and per-invocation emulated execution. Do not impose lifetime observation counts, finite test slots or a fresh owner/publication/pin approval for each development run. Retired qualification protocols are historical evidence, not current permissions or routing; use the active workstream's development contract. Escalate scope, architecture or security decisions, actual resource blockers and repeated failed fixes through the installed GSD workflow.
- Prefer branches and PRs, protected green main, current-revision checks and an independent review pass. Triage relevant open issues/PRs at milestone start and shipping. Do not bypass protections or treat stale green checks as approval.
- Automate repeatable verification and release tasks within the authorized workflow step. In addition to the user's workflow/model checkpoints, surface unavailable credentials/account decisions or physical evidence that actually requires human involvement. Keep the unverified claim narrow and continue independent work within the approved step.
- Keep CI small and reliable. Measure critical path and runner-minutes, remove duplicate preparation, bound parallelism by memory, and cache only when it helps. Retain cold builds and fail-safe change classification.
- Pull-request CI is Linux only. macOS and Windows run on the scheduled platform workflow when `main` changes, and must pass before a release; the release workflow builds and verifies all three platforms before publication.
- Bind releases to tested commits and artifacts. Stage complete releases before publication; verify token/event behavior. Keep untrusted PR execution separate from signing/publishing authority.

## Public repository hygiene

- Original Glueyneo work uses MIT. Preserve imported licenses/notices and audit each dependency and fixture at an immutable revision. No game/BIOS redistribution without an established right.
- Keep commercial ROMs, BIOS, private save states/captures and private test outputs outside Git and public CI. A hash identifies bytes; it does not establish redistribution permission.
- The library requires no secrets. Explicit local automation may use ignored .env.local; use GitHub Actions secrets for CI credentials and configuration variables for nonsecrets. Never print secret values or dump environments.
- Do not publish personal absolute paths, private emails, machine identifiers or private repository/account URLs. Check staged files, commit identity, generated docs, debug paths, archives and logs before public publication. Use an established public/noreply identity.
- Other projects used as research evidence are read-only unless the user separately requests changes there.

## Communication

- Keep chat updates focused on outcomes, decisions, blockers, and the next action. Put workflow details, hashes, audit history, and exhaustive test counts in linked artifacts unless they affect a decision or action.
- Surface only details the user needs to decide or act; keep routine GSD bookkeeping out of chat.
- Answer the user's direct question first. When blocked, name the missing item and its effect in plain language; avoid workflow jargon, repeated status boilerplate, and long explanations. Give only the next action the user actually needs to take.
- At workflow handoffs, state whether context can be cleared, what checkout or private evidence must be kept, the exact next command, what it starts, and who acts next. Give this as a direct recommendation, not a generic "would you like to resume?" question.
- Treat continuation within the approved task as the default. If approval is required, name the exact scope or acceptance change, recommend one path, and explain why approval matters.

These rules capture project preferences, not an assertion that the proposed tooling, tests or automation already exists. Respect applicable runtime permissions and higher-priority instructions.
