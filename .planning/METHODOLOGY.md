# Discussion and decision method

Current user preferences, clarified 2026-10-01 and updated by the 2026-10-16
development reset. Apply these to each GSD discussion and substantive decision.
Adapt the analysis to the phase and evidence available.

## Workflow and model control

### Communication preferences

Standing user correction, 2026-10-30: speak as an engineering colleague in
plain, direct language. Explain workflow terms through their practical
consequence. Keep hashes, internal IDs, detailed counts and audit metadata in
linked artifacts unless needed for a decision. Progress updates report new
information; during long waits, one brief factual line suffices. End with the
actual outcome, remaining defects or blockers and next useful action, usually
one short paragraph or at most three bullets; say when no user action is needed.
Ask only when the answer changes scope, authority, risk, cost, an irreversible
action or a required workflow boundary. Continue routine authorized work and
bookkeeping without acknowledgments or prescribed reply phrases. Preserve an
unresolved safety stop automatically; removing a redundant confirmation grants
no authority for live tests, risk acceptance, another budget/window or phase.

Additional user correction, 2026-10-30: when authorized work remains and no
user action is needed, keep working. Carry planning through implementation,
tests and review within the selected phase. Stop for a real decision or the
required named workflow/phase/milestone boundary; removing an unnecessary
confirmation is not a reason to leave the task idle.

Additional user correction, 2026-10-30: at every pause or handoff, state in
chat what is happening, the concrete blocker and its consequence, the
recommended next step, and exactly who acts next. Explicitly distinguish
waiting for the user from continuing work. If no blocker exists, say so;
do not imply that an agent is continuing after the named workflow pause.

Before asking about a risk or decision, summarize it in plain language and
recommend a concrete path when the user has no strong preference. Linked
documents are optional detail, not required reading to understand the choice.
An uninformed or indifferent response does not accept risk or remove a stop.

Additional user correction, 2026-10-30: prefer the least disruptive remedy
supported by evidence. For stuck project tests, inspect attributable processes
and consider targeted cleanup first. Recommend a whole-machine restart only
when its necessity and impact are established.

- For plan/execute/verify work, apply [shift-left verification](#shift-left-verification-and-minimal-human-handoff). For CI, shipping, CD and release recovery, also apply [CI/CD efficiency review](#cicd-efficiency-review). These are standing defaults; do not repeat the policy interview.
- Outside an explicitly authorized autonomous run, pause after each named GSD
  step: initialization, discuss, plan, execute, verify and shipping; also pause
  before a new phase or milestone. The autonomous-run rule below is the exception.
- State what finished, what remains, and the proposed next step. Let the user
  continue and choose the model before starting that step.
- Do routine work autonomously inside the approved step. A workflow pause is
  not a request to seek permission for every tool call or implementation detail.
- Keep automatic advancement off unless the user explicitly enables it for a
  specified run. Inherit the user-selected session model; do not assume the
  expensive kickoff model should be used throughout the project.

### Autonomous milestone runs

Standing user direction, 2026-11-10: when the user invokes
`$gsd-autonomous --ws <workstream>`, treat that invocation as authorization to
auto-chain the installed discuss → plan → execute → verify workflow for the
remaining phases in that workstream's current milestone, then perform its
required audit, completion and cleanup steps. Do not pause at each named step
to ask whether to continue; keep the user informed with concise progress and
stop only for a real decision, unresolved blocker, or safety hold.

Reaffirmed user correction, 2026-11-10: the intended resume command after a
context reset is `$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`, continuing
through the end of the current milestone, not a replacement single-phase
execute command. Apply the discussion fan-out, adversarial synthesis,
primary-source research, useful automation and CI/CD efficiency defaults below
at every relevant step without asking for the boilerplate again. Completion of
a focused diagnostic is not by itself a reason to end an otherwise authorized
autonomous run; continue useful in-scope work until a real boundary remains.
Keep a detailed next action and reopening triggers so later chats do not repeat
settled work. This reaffirmation does not implicitly lift an explicit safety
hold or grant another specifically limited visible action.

For each discussion, use the project goal and relevant stakeholder/technical
roles, fan out to independent subagents when they add distinct evidence or
perspectives, and continue only while new perspectives are useful. Research
primary sources when the question benefits from verification, challenge the
leading recommendation adversarially, and synthesize one context-specific
recommendation. Proceed with it into planning and execution; surface only
choices that materially change scope, authority, cost, risk or acceptance.
Resolve ordinary implementation choices from the user's recorded preferences
instead of re-asking settled questions.

For each verification, automate every acceptance claim that useful machine
evidence can decide, favoring existing routes and meaningful integration,
end-to-end and smoke seams. Target zero required human UAT; use local throwaway
checks when they provide feedback, and add recurring CI coverage only when its
ongoing fault value justifies its cost. Apply the standing [CI/CD efficiency
review](#cicd-efficiency-review) to active and completed runs.

This authorization applies to the named autonomous run only. It does not
clear an existing GUIHOLD or other explicit safety stop, change pinned evidence
identities, authorize a new visible interaction, or bypass distinct shipping,
publication, security or risk boundaries. Preserve those holds and return only
the narrow action that genuinely requires the user.

**Explicit v0.3 frontend-work authorization, 2026-11-10:** the user answered
yes to resuming held Phase 08 diagnostics and bounded Phase 08/09 frontend
tests, including PID-verified activation when needed, and directed the agent
not to ask again for those actions. Phase 08 GUIHOLD and its diagnostic deferral
are resumed for this autonomous milestone run. The earlier Phase 09 single-
activation limit is superseded for future fresh bounded tests in this scope;
its used wrapper/output remains immutable and must not be rerun or relabeled.
RetroArch may open and take foreground through the owned-PID method. Apply
existing resource caps, private-progress isolation, source/input binding,
before/after PID checks and cleanup. Diagnose failures and perform justified
bounded repair/retests within the run without another permission request.
Preserve acceptance criteria: activation-assisted diagnostics do not prove a
foreground-free claim. CUA app/path binding remains prohibited for this route;
OS permission changes and materially new scope/risk/acceptance decisions remain
separate boundaries. Prefer automated process-local input and useful machine
evidence; a legacy Terminal checkpoint is a technical fallback to evaluate,
not an instruction to re-ask this already-granted authorization.

**Later user correction in the same run:** launch automated apps/tests in the
background by default. The user is doing other work on this shared computer and
finds focus stealing very disruptive. Earlier activation authorization permits
only a specific check that genuinely needs foreground; it is not a default or
a throughput remedy. State the concrete need before any necessary bounded
activation. A background timeout requires diagnosis, not silent foreground
fallback. Keep the existing test caps and evidence criteria. This correction
supersedes blanket Phase 08 ZIP activation assistance; normal runs and Phase 09
no-focus checks preserve foreground ownership.

**Approved private host-pacing policy:** the owner explicitly approved
`video_vsync=false` only for the automated process-local qualification profile;
ordinary player/default configs stay true. This is the exact test-only exception
in the active Phase08 host-pacing decision, conditional on every original guest
clock/input/capture/native RGB/audio/120-second predicate and fresh source/core/
config binding. Implement its concrete fields, strict historical reconstruction,
negative/default-preservation tests and documentation without asking again for
each slice. It is not permission to change unrelated settings, guest pacing,
limits, or normal player defaults, and it admits no prototype or stale receipt.

### Codex Git metadata access

Standing workflow correction, 2026-10-31: Codex's macOS `workspace-write`
sandbox protects the entire `.git` path as read-only, even when the project
files are writable. This is a runtime boundary, not a repository permission
mistake; adding `.git` to writable roots does not override the protection.
OpenAI documents this behavior in its
[sandbox guidance](https://learn.chatgpt.com/docs/agent-approvals-security#protected-paths-in-writable-roots).

At the time of this inspection (2026-10-31), the user's Codex settings already
used `workspace-write`, `approval_policy = "on-request"`, and
`approvals_reviewer = "auto_review"`.
For a user-authorized, file-scoped GSD writer that also stages/commits, invoke
the exact command through the tool's `require_escalated` path on its first
call, with the worktree and target files named in the justification. Let
auto-review handle that one command. A permanent allow rule for the general
GSD commit prefix would cover more files than each scoped commit needs. Do not
switch the session to full access, add broad permanent Git rules, or hand
routine commits to the user.

If a plain GSD writer has already returned `staging_failed`, preserve its file
changes and issue one narrowly scoped GSD `query commit --files ...` call with
`require_escalated`; do not rerun the writer, because it may rewrite timestamps
or other evidence. If the scoped escalation is rejected or unavailable, stop
and give the user the exact command and affected files. Keep the writer or
commit invocation isolated from `git status`, diffs, and unrelated commands.

### Workflow handoffs

Standing user direction, 2026-10-30. The pause between steps lets the user
review the result, change models, or clear the chat and run the next command.
The next command starts the next step; a separate "go ahead" reply in the old
chat is unnecessary.

Before ending a step:

1. Save the result, decisions, failed attempts, remaining work, blockers and
   exact next command in the current STATE and relevant reports. Record the
   commits and distinguish unfinished agent work from existing user edits.
2. Check those files from disk as a fresh agent would. Confirm that the needed
   summaries, verification/UAT reports, receipts and referenced local evidence
   exist and agree with the next action. Important information must survive
   without this conversation, a running agent, or an unsaved tool result.
3. Use the installed GSD read-only initialization/status queries to check the
   command's phase and workstream. Check essential ignored logs/artifacts too;
   a fresh clone or deletion of build output can lose local evidence. This
   check does not run the next workflow or repeat unchanged test campaigns.
4. Finish in plain language: what is done, what remains, whether it is safe to
   clear context, where the needed information is saved, and what the command
   will do. Use the project's technical terms where useful; replace vague
   workflow language with concrete actions.

If the files are incomplete, save the missing information before offering a
context reset. If a real blocker prevents that, name exactly what would be
lost and what must be saved. State the actual check performed rather than
promising that context is safe merely because a handoff file exists.

Example closing message after the checks pass:

> The code and tests are finished. Everything needed for the next step is
> saved in STATE.md and the phase reports. You can clear this chat and run
> `<exact OpenGSD command>` in this checkout. It will check the remaining
> acceptance items using the saved test evidence.

The incident and rationale are recorded in
[GN-WF-01](preparation/2026-10-30-workflow-handoff-LEARNINGS.md).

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
   from relevant products and ecosystems. In autonomous discussion, use
   independent subagents for distinct useful perspectives and context
   efficiency; stop at diminishing returns and scope roles to the actual
   decision.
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
   helpful. During an authorized autonomous run, follow the coherent synthesized
   recommendations into planning/execution and surface only decisions that
   materially change scope, authority, risk, cost or acceptance. Outside that
   run, pause at the named workflow boundary.

For UI/UX work, add relevant design/accessibility roles and examine existing
conventions, least surprise, interaction patterns, consistency, visual hierarchy
and usability. Select rendering, 2D/3D graphics, audio or other specialties only
when the current scope needs them.

## Player feedback, sibling lessons and rolling direction

Owner direction, 2026-10-30 during next-milestone scoping: make it easy to try
commercial Neo Geo games in RetroArch and give brief ordinary feedback about
what worked or failed. Treat that voluntary play as scoped additional evidence;
agents own reproduction, diagnosis and useful regression coverage. Do not turn
it into recurring manual UAT or require tedious forms/capture labeling. Keep
commercial media, BIOS, personal results and derived captures outside Git.

Use sibling projects read-only to recover explicit user intent and demonstrated
mechanisms. Distinguish intent, proposals, implemented behavior, accepted results
and unknowns. Transfer useful setup/docs/host-boundary practices; reproduce the
receiving project's behavior and retain its own hardware, dependency, safety and
development contracts. Fan out on independent decisions and stop when further
research would not change a recommendation.

At milestone start and close, reconcile what shipped, recommend the next useful
deliverable, retain a preferred follow-on and alternatives, and keep longer
horizons directional with promotion/revisit triggers. Only approved scope enters
the execution roadmap. Player-facing docs should make current status, first
play, controls, save/state distinctions and recovery easy to find; developer
detail belongs in linked guides. This methodology does not authorize later
implementation steps, alter source-bound acceptance or authorize changes in Playstead.

The researched recommendations and pending scope decision are recorded in
[the milestone proposal](preparation/2026-10-30-player-first-milestone-recommendation.md).

Follow-up owner clarification, 2026-10-30: prioritize loading the existing core
and exercising the real GitHub release → download → install → RetroArch play
path. Broad compatibility expansion must not delay trying the existing game.
Treat CI/CD and player delivery as used, tested paths; retain their exact-source
checks and existing publication boundaries. The [fresh release/path check](preparation/2026-10-30-release-player-path-check.md)
records what is available now and what remains untested.

Latest owner prioritization, 2026-10-30: ordinary game ZIP loading and BIOS
discovery must lead to useful personal RetroArch gaming ASAP, then Playstead.
Last Blade 2 is the explicit new target after its failed load; do not silently
substitute an easier title or report archive recognition as successful play.
Keep documentation and useful incremental releases alongside early vertical
slices. A new title needs genuine board/runtime and progress behavior, not
renaming bytes as the previously admitted profile. The current workstream's
[requirements](workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md) and
[rolling direction](workstreams/cpu-bus-diagnostic-sdk-alpha/PRODUCT-ROADMAP.md)
own proposed scope and ordering; later workflow approval boundaries remain.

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
- Bound each development session by time, tokens and host resources, and each
  invocation by emulated execution and output limits. Record effort spent on
  failed and reverted work. Do not use lifetime observation counts, finite test
  slots or a substantive-attempt counter that a tooling halt can consume.
- Ordinary development iteration is authorized inside the selected step:
  reproduce a fault, fix in-scope runtime/test/harness code, add a regression,
  rerun affected checks and review the repair. Preserve failures; a rerun may
  diagnose them or verify changed code, but cannot erase them or relax the
  acceptance contract. Follow installed GSD deviation/debug rules for genuine
  scope, architecture or security decisions and repeated failed fixes.
- Treat process-local command writes as requests, not proof of effect. Bind a
  state-changing command to a source-supported result from that same process:
  an exact input/video row, a save/load/replay event, or another checked state
  transition. Put recovery controls on the observed operation and acknowledge
  each step; keep ordinary-core load/unload checks separate from tracer recovery.
- For a macOS UI activation of a frontend launched as a subprocess, compare the
  running frontend PID set immediately before and after the UI binding/action.
  An app name, bundle path, or window title does not prove the UI tool bound to
  the owned child; app resolution can leave a separate frontend process behind.
  Require the activated window to map to the owned PID before treating the
  action as a valid diagnostic. If the process set changes or PID ownership is
  unknown, preserve the receipt as contaminated/unknown, close only the extra
  process created by that action when attribution is clear, and stop before any
  next frontend launch. Do not repeat the activation through the same binding
  until a PID-bound method is established. The supported macOS route is to get
  `NSRunningApplication` from the owned process identifier, call its
  `activate(options:)` method,
  and verify that `NSWorkspace.frontmostApplication.processIdentifier` matches
  that same PID. See Apple's [PID initializer](https://developer.apple.com/documentation/appkit/nsrunningapplication/init%28processidentifier%3A%29),
  [activation method](https://developer.apple.com/documentation/appkit/nsrunningapplication/activate%28options%3A%29),
  and [frontmost-app property](https://developer.apple.com/documentation/appkit/nsworkspace/frontmostapplication).
  This native host-control helper does not change the C core or add a runtime
  dependency. Implement and verify it before any further visible diagnostic;
  until then, the current app-name/path UI binding is prohibited for this test.
- Treat files named by private or ignored qualification manifests as immutable
  evidence inputs. Before the first configure or build command, run the
  manifest's no-launch build preflight against the exact preset and confirm
  every input path is outside that preset's binary directory. If an input is
  currently stored in a build directory, copy the complete required pair to a
  new owner-only, read-only content-addressed directory outside every build
  tree and create a new manifest before building. A checksum detects changed
  bytes; it does not stop a build from replacing the file. Check identities
  again after the build. Never build over a pinned artifact or change its
  manifest digest to make the run pass. An identity mismatch is a stop until
  the exact input is restored or a separately authorized evidence change is
  made.
  The 2026-11-10 workflow defaults now configure, build and test through
  `owned-debug-isolated`: the inherited `owned-debug` command could otherwise
  rebuild over pinned frontend inputs during an automatic phase gate. This
  safer default does not replace each manifest's before/after build preflight.
- Before creating a route/audio manifest for a new attempt, reserve a fresh
  owner-only output root with no-replace creation and bind that exact root in
  both `output_dir` and `shared_screenshot_directory`. Keep the latter exactly
  `<output_dir>/shared-screenshots`; audio runs must create that owner-only
  directory before launch because their recorder requires it to exist. Updating
  only an environment variable cannot move a manifest-bound output. Build an
  audio manifest from the latest validated route identity and confirm its
  route-tool and witness digests match before binding. For child receipts,
  compute relative artifact paths from the same child output root that the
  validator reopens; keep shared recorder/configuration artifacts at the
  enclosing audio root.
- Preflight cross-module filesystem handoffs with the exact workspace and
  report paths the orchestrator will pass to the child library. Separate unit
  checks can miss a deterministic contract mismatch, such as an orchestrator
  creating an owner-only ignored Phase 09 workspace that the smoke helper
  rejects solely because it is inside the checkout. Add a no-launch integration
  regression that sends the real generated path through the child's actual
  workspace validator; preserve its owner/mode/ignore checks and keep ordinary
  checkout paths rejected.
- Before a fixed-deadline guest route, estimate wall time from the required
  guest rows and the latest comparable measured throughput; label results from
  stale source identities as diagnostics, not acceptance evidence. Sample host
  load against logical processors when available, treating it as context rather
  than proof of cause. If a live run falls far below expected throughput while
  the host is heavily loaded, preserve its failure and wait for materially
  better conditions before another full run. Keep the frozen deadline; do not
  raise it to make a slow run finish, and do not terminate processes that
  cannot be attributed to this task.
- For paired frontend children, do not let a shared base config direct their
  savestate/replay slots into the enclosing audio work directory. Give each
  cold child an owner-only savestate directory selected by a minimal
  per-child `--appendconfig`; retain and validate its digest and confirm the
  frontend log resolves that directory under the child's output root. Preserve
  the shared base config identity across the pair.
- `Path.mkdir(mode=0o700, parents=True)` does not apply that requested mode to
  intermediate parents; they are created using the process umask. Create every
  private directory level explicitly and add a mode regression for each
  retained work/capture/state directory before another live run.
- Before a bounded live qualification, compare the frozen schedule's maximum
  sample and callback-record counts with the core, parser, log, and retained
  receipt limits. The smallest applicable limit must fit the schedule with
  headroom, or the run is not ready to launch. Size the bound to the measured
  schedule plus margin, not an arbitrary oversized campaign. Keep each stream
  bounded and preserve an explicit overflow failure.
- When a supervisor relies on separate native child processes, save each
  child's bounded merged output to an owner-only, no-replace log immediately
  after it exits. A summarized failure should still retain the child's exact
  assertion and field/offset diagnostics, so the next investigation does not
  need to recreate a costly frontend capture merely to recover process output.
  Cover the byte cap, private permissions, and no-replace behavior in a fast
  generated test.
- When a live route catches an unexpected internal exception, keep the public
  failure reason generic but retain a bounded traceback in its owner-only work
  directory and bind the path, size, truncation status and digest into the
  failure receipt. Do not print the traceback to chat or ordinary logs. A
  generated test should prove the cap, permissions, receipt binding and
  no-replace behavior before another expensive route is launched.
- On managed macOS, `/usr/bin/pgrep` may fail because its process-list service
  is unavailable even while the native process table can be read. Keep the
  single-instance guard, but enumerate with bounded `libproc` PID/path calls;
  skip only processes that disappear during the scan and fail closed on
  inaccessible identities or a truncated PID buffer. Cover those cases with
  generated tests and exercise the native API before a live launch.
- If RetroArch exits before its startup marker, bind its exit code and bounded
  log sizes into the private failure receipt. A generic early-exit reason and
  empty process log do not reveal whether the frontend crashed or simply
  returned before initialization.
- When process-start replay can deliver its first scheduled input near a
  startup-readiness callback, do not require neutral input for the entire
  readiness read. Bind the collector to the exact frozen sample-to-mask
  schedule from the outset, then keep the later event/frame checks. This
  accepts the scheduled sample that arrives in the same buffered read as
  readiness while still rejecting any mask at the wrong sample.
- If a paused screenshot guard detects progress, retain both before/after
  guest-frame and video-callback sequence numbers in the private failure
  receipt. The reason alone cannot distinguish a delayed callback from a guest
  frame advancing, and repeating a full route without that distinction wastes
  a complete frontend run.
- For the pinned RetroArch macOS build, keep stderr as the authoritative runtime
  and callback log. Its `verbosity.c` also mirrors logs to buffered stdout, so
  merging whole streams duplicates observer records. When a process-local
  command returns its acknowledgement on stdout, drain that stream separately,
  discard mirrored log lines, and retain only the bounded recognized protocol
  replies. Sending stdout to `DEVNULL` can make a real command succeed while
  the supervisor waits forever for an acknowledgement it discarded. Keep
  generated launch and stream-pump tests for this split contract.
- The pinned RetroArch BSV reader omits the neutral bootstrap mask and consumes
  its first stored row at guest frame 2. Map a frozen guest-frame target `N` to
  mask index `N-1`; validate the sampled guest-frame sequence, not only the
  generated array. Keep compatibility-prefix indexing and route replay indexing
  distinct where their bootstrap conventions differ.
- The diagnostic core has a fixed 1,024-record observation cap. A 3,600-frame
  route must not enable dense L3 video observation for every row. Derive dense
  windows from the frozen selector events and source-bound screenshot frames,
  conservatively bound B/S/V/R/P records before launch, and retain the explicit
  exhaustion marker as a failure.
- When a child creates receipt inputs itself, reap it first, then check and
  tighten each retained file to owner-only before hashing or reopening it.
  A private parent directory does not satisfy a file-mode contract.
- Before a long stateful frontend run, inspect the exact pinned version's
  control flow and probe the risky command transition with a short bounded
  route. A successful stdin write proves only delivery to a pipe. Require a
  frontend/core acknowledgement tied to the intended frame and a following
  sentinel that proves the control took effect. Record issued commands
  separately from observed results; never set a completion field when the
  command is merely written. Keep video-callback sequence separate from
  per-frame input/audio rows when the frontend can pause between video calls.
- RetroArch can sort savestates into a per-core subdirectory even when an
  explicit `savestate_directory` is configured. On 2026-11-09 the LB2 route
  wrote `lastbld2.replay0` at the configured directory root while RetroArch
  resolved slot zero under a `Glueyneo` child directory. The selector replay
  reached natural EOF, but that only proved the prior replay ended; it did not
  prove the next slot file was discoverable. For process-local replay
  replacement, explicitly disable per-core, per-content and content-directory
  savestate sorting, validate those effective config values before launch, and
  compare RetroArch's logged runtime `.state` target with the configured
  private path as soon as startup is ready. Derive the `.replay0` location from
  that observed target, require natural EOF before slot playback, and bind both
  paths and markers in the raw receipt validator. A successful stdin write or
  EOF marker alone is not slot-readiness evidence.
- On 2026-11-09, a `PAUSE_TOGGLE` + `PLAY_REPLAY_SLOT 0` batch after the route's
  final `FRAMEADVANCE` let RetroArch run 114 guest frames before the command
  reply timed out; nine observed nonzero rows matched the active BSV schedule.
  This shows the batch started playback but lost the intended paused boundary.
  An earlier direct slot-command attempt stayed at the readiness frame, but it
  timed out before a frame step could prove whether playback started. The next
  bounded route attempt queues the direct slot command while paused, then uses
  the existing frame-step witness to verify the actual BSV masks before waiting
  for the reply. That direct attempt did observe the active BSV masks, but the
  reply still timed out because its launcher sent stdout to `DEVNULL` while the
  supervisor read stderr. The pinned `command_play_replay_slot` implementation
  calls the stdin replier on stdout
  ([pinned source](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/command.c#L771)).
  The fix drains stdout separately, discards mirrored log lines, and retains
  only recognized protocol replies in an owner-only bounded file. The strict
  receipt reopens that file and checks its exact reply and digest. A successful
  slot route also showed one later replay-completion marker after active input,
  but still only one natural EOF for the selector replay. The validator allows
  at most that one later completion and requires it to follow an observed active
  input row. Preserve the explicit reply and exact sampled-frame alignment as
  acceptance evidence; do not substitute a pipe write or EOF marker.
- Before launching an expensive cross-component qualification, run the
  independent native witness against a generated fixture for the selected
  hardware profile. Check its accepted profile, region count and media-size
  bound against the route's actual media contract. Keep that compatibility
  check in the fast CTest path so a witness that only understands an older
  profile fails before a frontend process starts.
- Give the native witness executable and the Python file that orchestrates it
  distinct names and identity fields in receipts. Before a frontend run, verify
  the resolved native runner is an executable file and use a generated test to
  assert that the subprocess receives that exact path; never pass the tracer
  source path merely because both artifacts are called a witness.
- Compare output hashes only for traces with the same documented format and
  frame schema. For independent traces with different encodings, decode and
  compare the shared input, time, video and audio fields instead of expecting
  their raw file hashes to match.
- For an explicitly authorized fail-forward identity migration, keep the old
  manifest and failure receipt unchanged. Put the replacement core pair in a
  new owner-only, read-only content-addressed directory outside every build
  tree, write a new manifest, and record source revision plus toolchain
  provenance. Do not treat the new identity as accepted until its actual
  behavior passes the existing independent witness checks.
- The isolated native state runner embeds `GLUEYNEO_SOURCE_REVISION` at build
  time. After any commit that moves `HEAD`, including documentation-only
  commits, reconfigure and rebuild `owned-debug-isolated` before using its
  reset-prefix result for input-compatibility acceptance. Source-content
  identity can match while the embedded revision is stale; keep the failed
  witness output, rebuild after the commit, and execute a fresh no-replace
  compatibility run instead of weakening its source-revision check.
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

Reaffirmed during Phase 06 verify-work on 2026-10-30: this is the default for
future steps, not a question to repeat. Persist machine coverage and reopening
triggers once, then resume from that disposition; hand off only a residual
claim automation cannot decide. See [Phase 06 reconciliation](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-UAT-RECONCILIATION.md).

Reaffirmed 2026-10-31 during Phase 08 verification: automate unit, seam,
integration, end-to-end and smoke evidence wherever it can decide the claim;
target zero human UAT. Reuse adequate unchanged source-bound evidence, record
affected reruns and reopening triggers, and add CI work only for recurring
fault value. This is a settled standing preference: do not re-interview the
user or request approval of machine-only results in later UAT sessions. This
continues PROJECT-D-45; it is not a new acceptance gate and does not
auto-chain named GSD steps by itself. Explicit autonomous-run authorization is
recorded under [Autonomous milestone runs](#autonomous-milestone-runs).

**Standing user direction, reaffirmed 2026-10-27 (PROJECT-D-45):** Target zero
required human verification/UAT. When every acceptance criterion has adequate
passing machine evidence, close verify-work from that evidence and report the
result. Do not invent an approval test or ask for a ceremonial confirmation of
an automated summary. This project direction supersedes the installed
verify-work workflow's all-auto-covered confirmation prompt and transition's
redundant mark-complete prompt for an already authorized verification step.
It does not auto-start the next named GSD step or phase: retain the separate
workflow/model pause and concrete next command unless the user separately
invokes the authorized autonomous milestone workflow above.

Reaffirmed again 2026-10-29 when resuming Phase 07 after repair 07-09: this is
the standing default for future GSD steps, without another policy discussion.
Use the recorded claim-to-command coverage and reopening triggers to avoid
repeating settled UAT. CI/CD efficiency review below applies whenever a run is
active or complete, including verification and shipping.

Reaffirmed 2026-10-29 during Phase 07 verify-work: use the existing automated
routes first, keep CI additions proportional to recurring fault value, and
persist the exact disposition/reopening trigger. The source-bound
[Phase 07 UAT](workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-UAT.md)
preserves two real machine failures, now resolved by executed repair 07-09 and
fresh affected checks during named UAT reconciliation. Zero human checks does
not erase those failures. Resume from the accepted disposition rather than
repeating the policy discussion, completed gap plan or unchanged campaigns.

The 2026-10-26 Phase 04 verification request reaffirms this as the default for
future work, without another policy interview. Reuse the existing automated
entrypoints and CI coverage before adding infrastructure. Record the final
claim-to-command disposition and its reopening trigger in the phase UAT and
active STATE so later sessions resume from settled evidence.

The 2026-10-27 Phase 05 verification request reaffirms this direction. Run
verification routes sequentially when they rebuild the same output tree: the
SDK preparation removes/rebuilds the importer, so a concurrent identity collector
can observe its temporary absence. Parallelize only independent read-only checks
or commands with separate build outputs; retain and diagnose such orchestration
failures instead of weakening freshness checks.

Use the installed coverage classifier before a handoff. Write verification refs
as block mappings with supported kinds (`unit`, `integration`, `e2e`,
`automated_ui`, `manual_procedural`, `other`); descriptive labels such as
`hosted` are evidence context, not schema kinds. Preserve superseded dated
verdicts under a phase `history/` directory with a supersession link so broad
phase-root scans cannot treat them as current blockers. Never alter a failed
receipt or suppress a current failing verdict to obtain a pass.

Persist each verification's automation disposition in its UAT and active STATE:
which machine claims are closed, their covered identity, the exact remaining
observation and the evidence change that would reopen it. Reconcile historical
`human_judgment` flags against later completed machine coverage rather than
inheriting a stale handoff. Deduplicate the same residual across plans and
requirements. Never interpret an automation request as a failed behavior or a
positive human observation. A passing upstream capture campaign cannot close
physical output or semantic recognition; repeating that unchanged campaign is
not progress. Retain that narrow unknown until suitable new evidence exists,
without regenerating gap plans or reopening closed machine checks. Phase07
applies this disposition in its [UAT](milestones/ws-first-playable-game-2026-10-24/phases/07-sound-and-scenario-qualification/07-UAT.md).

Optional brief gameplay is welcome when it can reveal a specific remaining
subjective issue; it is not a prerequisite for machine-covered acceptance.
Before a human handoff, name the narrow claim, the automated route attempted,
why it cannot decide that claim, and the minimum useful human action. Add
recurring seam/integration/end-to-end/smoke coverage to existing local/CI
entrypoints when the fault value justifies its cost. Keep private game evidence
local. A completed UAT is durable for its covered implementation, environment
and criteria; administrative planning edits alone do not reopen it or justify
another gameplay campaign. Record an actual regression as a new finding.

The user clarified that occasional brief normal gameplay feedback is fine; tedious labeling and recurring manual testing are not. There is **no lifetime human-session limit**. Earlier attempts are history, not permission counters. Retire the landmark-labeling route. Automate every claim that machine evidence can reasonably establish; request only brief residual human observations when genuinely needed. Current original-strict qualification is fully automated, so no mandatory human semantic row or gameplay retry remains. Per-invocation host/emulation/output bounds and named workflow pauses still apply. Partial old labels remain unknown/unvalidated, and optional play usability must not be confused with qualified causal evidence.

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
evidence. For machine-checkable plan prohibitions, record the explicit
`verification: test` tier and the named existing test/enforcement evidence when
the check is wired. Do not leave untyped planning placeholders to become an
artificial human disposition at verification. If enforcement is missing, add
or repair the smallest useful check; a typed label alone is not pass evidence.
Preserve the prior verdict and request focused re-verification after repair,
without repeating unchanged positive campaigns. Keep current-revision machine evidence separate from historical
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
   `--history-allowlist write` and receipt commits as one command from an
   explicit absolute worktree root. Do not chain them with `cd`, `git status`,
   `git diff` or log queries, and check that the target worktree is the one the
   evidence belongs to. On Codex/macOS workspace-write, follow
   [Codex Git metadata access](#codex-git-metadata-access): request a
   file-scoped escalation on the first authorized GSD writer call because
   `.git` is protected read-only. If that scoped escalation is rejected or
   unavailable, do not try a broader workaround; hand the user the exact
   command as `! <command>`, name its files, and continue independent work. New
   repository tooling should write tracked evidence in the same command that
   produced and checked it, so that no separate write step is left to be
   denied.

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

## Command and qualification efficiency review

Standing user direction, 2026-10-31: sanity-check runtime and optimization
opportunities before every meaningful command, especially commands that keep
the shared computer busy or require the owner to wait. Read existing reports
and timestamps first; when the bottleneck is unclear, time one narrow,
representative slice before starting the full campaign. Look for repeated
builds, repeated setup, duplicated cases, and deterministic prefixes that can
be safely reused. Distinguish measured timings from estimates in updates and
handoffs.

Keep the fast development loop separate from full acceptance. An optimization
may reuse work only when exact inputs, code identity, and relevant state are
bound and revalidated; it must not shorten frozen emulated schedules, weaken
predicates, or turn cached output into new acceptance evidence. Preserve cold
and full-path checks where they establish a distinct claim. Record the measured
baseline, the in-scope reduction, and any remaining user-visible time before a
shared-machine run.

Phase 08 background qualification lesson: measure the runtime build profile
before solving throughput with focus or longer waits. The isolated existing
optimized observation profile showed exact bounded state/RGB/PCM/sample-count
agreement and complete retained PCM agreement, with about4x prefix CPU reduction
on this host. Use the explicitly guarded observation build profile in the
qualifier, keep importer/development builds and pinned evidence separate, bound
build jobs, and run the relevant compiled contracts. A profile change gets fresh
artifact/source-bound actual evidence; it does not permit mixing old receipts,
changing guest clocks or unapproved frozen frontend settings, increasing deadlines, or
claiming an unmeasured raw trace/performance result.

Phase 09 local qualification lesson (2026-11-09): after changing the
qualification tool, allocate new no-replace manifests and outputs and refresh
the tool digest. The input-compatibility preflight intentionally accepts the
current tool digest, so also load route/audio manifests through the strict route
path before launching the frontend. The saved `execution.env` values must be
exported to child processes (`set -a; source ...; set +a`, or explicit
`export`); a plain zsh `source` does not make them visible through
`os.environ`. Bind screenshot video identity from the callback verified by the
capture itself, then require strict receipt validation before reporting a live
route pass or starting dependent audio. On this macOS host, the pinned Cocoa
RetroArch/core Mach-O binaries cannot run in Docker Desktop's Linux VM; when a
launch is blocked in AppKit by the sandbox, use a scoped command escalation for
that bounded process and keep its pinned inputs/configuration/caps unchanged.
The 2026-11-10 no-focus compatibility run reproduced the AppKit registration
abort before guest execution, then passed the identical bounded command in
the scoped host-compatible context. Use that established context on the first
launch of this pinned Cocoa route; do not repeat the known sandbox failure as
a prerequisite. This remains per-command access under the existing frontend
authorization, not a machine-wide permission change.

Phase 09 continuation lesson (2026-11-10): before comparing identities across
helpers, name the artifact domain each path represents. The selected game ZIP
is RetroArch's launch content; the normalized GNMV bundle is an independent
comparison input for state witnesses. Keep their paths and digests separate,
revalidate each against its own captured identity, and add a regression where
the valid files are intentionally distinct plus stale-path/byte rejection.
When a private run stops before process launch, classify its earliest stage
and validate the relevant contract before rebuilding or repeating upstream
frontend evidence. For native acceptance binaries, choose the host-compatible
process environment first; a container that cannot execute the pinned binary
cannot make the same acceptance claim.

Phase 09 process-local input lesson (2026-11-10): a host-input restriction can
remain even after one smoke or compatibility path is converted. Trace the
input transport through every nested frontend flow before calling the migration
complete: route controls, state export, importer slot changes and load, suffix
replay, SRAM seeding, pause/resume, and cleanup. Keep these paths on one owned
stdin/BSV contract and add regressions that make keyboard preflight or
`HeldMVSKeys` fail immediately in each process-local owner. A preflight failure
before launch is a workflow wiring defect when the selected path is already
authorized process-local input; removing the preflight alone only exposes the
next host-input call. Selective automation-path coverage is cheaper than a
live retry and prevents spending a full frontend campaign to discover a nested
legacy call. Finish focused tests and independent review before freezing
manifest source hashes; then create fresh no-replace manifests and outputs once
for that settled source. A later accepted source fix invalidates those hashes,
so doing identity refreshes before code review repeats manifest work.

The first fresh continuation then exposed a separate wiring gap: its production
control called the legacy desktop screenshot smoke, which did not configure the
copied Neo Geo system BIOS used by the current ZIP lane. Use the same owned
stdin-controlled frontend path as input compatibility, prepare the isolated
BIOS directory for ZIP content, and require the existing 720-frame video
checkpoint before unload. Keep the sanitized startup diagnostics with private
failure reports so a frontend exit is distinguishable from a gate or input
failure without repeating upstream runs.

The first fresh route after that repair exposed a startup race: the first BSV
selector input was scheduled at guest row 536, only three rows after the BIOS
startup-ready witness at row 533. A process-local pause issued at that point
could miss the input before its stable-pause acknowledgement. For BSV routes,
pause with a bounded neutral lead, verify startup readiness while paused, then
frame-step to the original selector row; the current route uses a 48-row lead
and keeps all selector masks and absolute rows unchanged. When generating local
route/audio manifests, set each
`shared_screenshot_directory` to that manifest's own
`output_dir/shared-screenshots`, create the private directory, and strict-load
both manifests before publishing their paths in `execution.env` or launching a
frontend. Preserve failed preflight receipts and allocate new output roots for
retries.

Phase 09 PID diagnostic lesson (2026-11-10): private local-state supervision
checks the native witness's compiled Git revision as well as its content and
configuration. A metadata-only commit can therefore make an otherwise unchanged
isolated witness stale. After the last relevant commit, configure and build
only the isolated `sdk_state_process` target, then use its existing tiny public
`export diagnostic` case to check revision, source-content fingerprint, Debug
configuration and unsanitized mode before spending a private frontend run.
The build-directory/core-pin preflight alone does not establish witness metadata
freshness. Preserve binaries/source used by failed receipts before refreshing
them; keep post-hoc native comparisons separate from the failed actual attempt.

### Workstream regression gate on installed OpenGSD 1.20.0

Observed 2026-11-12 during Phase09 readiness: the installed regression discovery
step searches flat `.planning/phases/`, while this project keeps current phase
reports under the active workstream. Resolve that directory from the installed
phase/workstream query and discover predecessor reports there. Do not count an
empty flat-directory search as a passing regression gate or create a symlink
that mixes workstreams. Record the exact scoped predecessor files and command.

The explicit project command remains `ctest --preset owned-debug-isolated`.
The installed runner does not append its discovered file list to an explicit
custom CTest command, so this command retains its full registered test scope.
Its prior full serial run measured1184.94s. The previous600s was an absent-key
fallback intended to bound watch-mode runners, not a user resource limit. The
project now sets `workflow.test_gate_timeout` to1800s so that required serial
regression can finish within an evidence-supported host-test guard. Keep preset
parallelism/memory policy unchanged; record measured results and preserve any
failure/timeout. This does not change frontend emulated frames, per-process
wall limits, frozen inputs, thresholds or acceptance requirements. Do not start
a duplicate broad suite solely for administrative metadata changes.

## CI/CD efficiency review

Reaffirmed 2026-10-31: apply this review by default whenever observing an
active or completed CI/release run; do not wait for another user reminder.

Standing user direction, 2026-10-29; applies during execution, verification,
shipping and release recovery. Whenever a CI or CD run is active or complete,
review available job/step timings, queue/dependency waits, critical path and
total runner-minutes for inexpensive improvements. Record the run/revision,
observed bottleneck, action or reason to retain it, and evidence needed for any
unmeasured candidate in the existing phase verification/delivery record. If
timings are unavailable, say so; do not claim a measured speedup or launch a
duplicate run just to collect a metric.

Prefer removing repeated preparation/builds and reusing source-bound artifacts,
bounded independent parallelism, safe cancellation of obsolete CI runs, and
existing change classification before adding a cache, job or service. Cache
only when measured restoration savings justify its cost; retain distinct cold
build, package and downloaded-consumer checks. Preserve unknown-path full
verification, exact current-commit checks, independent review, failure evidence,
privacy, untrusted-job isolation, signing/publishing boundaries and complete
staging before publication. Verify any change with the affected policy, negative
controls and consumer checks; fewer assertions or weaker gates are not savings.

Apply low-risk in-scope repairs within the authorized step. Record larger or
unmeasured opportunities once with a concrete revisit trigger; do not make
speculative CI tuning another acceptance gate or restart an unchanged campaign.
The aim is shorter feedback and lower runner cost with the same fault coverage.

## Solo-maintainer hosted approval policy

PROJECT-D-50, explicitly approved by the user on 2026-10-25: independent GSD
review of the exact commit satisfies the review prerequisite; do not require
a second GitHub account or human approval as a staffing prerequisite. Keep strict
current-head required checks, protected green main, evidence-backed review
findings, untrusted read-only/no-secret execution, scoped trusted release jobs
and every artifact/download/rights gate. Retain GitHub's first-time-contributor
approval setting. The first live fork approval/run remains a deferred,
unverified observation until a contributor exists; it is not a release blocker
and must never be reported as exercised from a trusted owner PR. This policy
removes no actual code/security finding and grants no protection bypass.

## Phase verification and gap closure

Dependency waves are scheduling details inside an approved execute step.
Develop the useful vertical slice and its targeted evidence first. Whole-phase
verification, independent review, security, validation/Nyquist and integration
checks still apply where the phase and installed workflow require them; run
them at the appropriate acceptance boundary. They are not a blanket preflight
for every reproducer, test rerun or in-scope bug fix.

Before proposing a gap plan, reconcile current findings and covered identities
with the existing report. Group actionable work that can be repaired and
reviewed coherently; do not create another plan solely because an old report
says `gaps_found`. Repair incidental in-scope defects and rerun affected checks
inside the authorized execute/debug step under the installed deviation rules.
If repeated fixes fail, change the debugging hypothesis or use the installed
debug escalation rather than generating another unchanged gap plan.

`$gsd-verify-work` closes UAT; whole-phase goal verification remains a distinct
acceptance check. After implementation changes acceptance-relevant evidence,
obtain the required current phase verdict and close only findings supported by
that evidence. Reconcile exact-text consumers when their contract changes and
rerun affected validators. Administrative STATE or handoff edits alone do not
require another whole-phase assessment just to refresh their fingerprints.

External, physical and user-directed blockers remain open. Do not generate a
plan merely to restate them or turn an unknown into a pass. Keep the current
state, concrete next action and covered evidence aligned so a context reset
does not replay completed work.

### Historical Phase 01 routing workaround

OpenGSD 1.15.0 was observed to route a stale `gaps_found` report without a fresh
whole-phase assessment. The exact reproduction is in [preparation
evidence](preparation/2026-10-04-gsd-verification-loop.md). That incident does
not establish the behavior of every installed version or require a verifier
before ordinary development. If the same routing defect is demonstrated in
the current runtime, invoke the `gsd-verifier` phase-goal contract once with
current implementation evidence and plans/summaries, then follow its actual
findings. Do not edit status or fingerprints to force a route, or repeat the
workaround without evidence that it applies.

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

## Development iteration after the Phase 05 reset

The user retired the finite observation/qualification protocol on 2026-10-16.
Its old plans, controllers and receipts preserve history; they confer no
current development permissions and must not be resumed or copied into future
plans. Use the active workstream's ordinary [development
contract](milestones/ws-first-playable-game-2026-10-24/DEVELOPMENT.md) and the installed GSD
workflow. A development invocation does not need a single-use owner, admission,
publication, coordinator capture or pin.

Start with the cheapest useful reproducer and capture the first fault with
enough context to distinguish hypotheses. Verify a proposed fix with a focused
regression, then rerun the affected integration path within the session's
resource bounds. Reuse a runner where practical; add machinery only for a
demonstrated fault. Preserve failed results and missing historical facts as
unknown. Never infer game progress from helper tests or document counts.

Record the exact code, input, tool and configuration identities needed to
interpret results. Those identities establish evidence coverage, not permission
for every subsequent local run. Keep private captures private. Preserve source
and oracle limits, negative controls, independent review and actual CI/security
requirements. Acceptance and release claims still bind to the tested revision;
the process reset does not establish any new emulator capability or pass a
blocked phase.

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
