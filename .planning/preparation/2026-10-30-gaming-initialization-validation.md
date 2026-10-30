# Gaming-first initialization evidence — 2026-10-30

## Outcome and scope

Upstream discovery is complete and the selected direction is saved as planning
v0.3 — Ordinary ZIP play and Playstead readiness. The user has approved all 12
requirements, committed at `054d9a27`, and separately approved the roadmap on
2026-10-30. Milestone initialization is complete, with approved Phases 08–10;
no plans, implementation or later named GSD workflow have started.
Current scope is in the workstream
[requirements](../workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md),
[execution roadmap](../workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md),
[rolling roadmap](../workstreams/cpu-bus-diagnostic-sdk-alpha/PRODUCT-ROADMAP.md)
and [state](../workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md).

## Research and independent review

Three focused background investigations completed: ZIP/BIOS and Last Blade 2
source feasibility; delivery/actual Playstead boundary; and independent gaming
scope/sequence. Their reports are indexed in the preparation README. Research
used current source, the supplied candidate/board ZIP directories only, official
libretro definitions and pinned reference metadata. No payload integrity,
emulation or gameplay was established. Sibling repositories stayed read-only;
their mutable worktrees are identified in the source reports.

Independent requirements/product review was clean. Independent technical review
found that LOAD-04's first wording implied a frontend could preserve a machine
it had already unloaded. The requirement now distinguishes native atomic
replacement from frontend failure recovery and existing saved progress. Explicit
GNFX/GNMV loading regressions were also added to acceptance interpretation.
No other actionable requirement/profile/safety issue was reported.

## Installed workflow checks and retained failures

- Verified installed identity `@opengsd/gsd-core` 1.19.0. Read the scoped ledger
  directly for completed v0.2; the installed latest-completed query still reads
  the shared root ledger and returns null. This known limitation is not an
  incomplete closeout or a reason to recreate prior phases.
- Read outgoing state milestone v0.2 before invoking scoped
  `state.milestone-switch --milestone v0.3 --name "Ordinary ZIP play and Playstead readiness"`.
  The installed handler reset frontmatter/body/progress together. Scoped
  `phases.clear --confirm --archive-version` used the captured outgoing version
  and cleared zero directories. Prior milestone archives were not altered.
- The installed shared PROJECT milestone-write guard excluded that section;
  Evolution already exists, so no shared PROJECT write was needed. The scoped
  workstream owns the current v0.3 direction despite older shared prose.
- First read-only initialization after the draft incorrectly inferred milestone
  name `proposed delivery order` from a heading beginning with v0.3. Replaced it
  with a proper version/name heading and separate delivery-order subheading;
  check the final read-only initialization for the curated name. No installed
  runtime was patched or parser warning ignored.
- The first new-link check failed because STATE referenced this not-yet-created
  validation note. Created this note and reran the check. The earlier failed
  output remains in the session; it was a handoff defect, not a runtime failure.

## Roadmap creation and review

A typed `gsd-roadmapper` created the scoped ROADMAP, STATE and requirement
traceability using the approved unchanged statements. All 12 requirements have
one final owner: Phase 08 owns LOAD-01/03/04, PLAY-01, DEL-07 and DOC-04;
Phase 09 owns LOAD-02, PLAY-02, FRONT-04 and STATE-05; Phase 10 owns DEL-08 and
HOST-01. The phases have five/five/three observable success criteria and TBD
plans. Early installable artifacts, documentation and a separately invoked
qualifying release belong to Phase 08; final proof is not the first release.

Independent review identified two wording/routing issues: “stale” snapshot
rejection would have excluded valid older historical states, and positive UI
hints could route core/docs work into unnecessary visual design. Corrected the
criterion to reject wrong-game/incompatible states while permitting valid older
states under declared SRAM policy; set UI hints to no and retained diagnostic
copy and existing frontend interactions explicitly. An initial patch attempt
failed its context match without changing files; the corrected patch applied.

Installed `roadmap.analyze` resolves three phases, zero plans/completions and
first phase 08; `validate.consistency` returns passed with no errors/warnings.
The previous source/privacy/link checks are rerun against the changed files
before parent handoff. These checks establish document/routing integrity, not
runtime or compatibility behavior. All private-media prerequisites stay open.

Fresh parent result after review repairs: 12 approved statements unchanged;
exactly one owner per requirement across 08/09/10; five/five/three success
criteria; inherited accepted-evidence/debt sections unchanged; five changed
documents and ten changed local links checked; zero limited-content or
whitespace findings. Required private resume reference and earlier downloaded
receipt/core exist locally. No phase directory, plan or execution was created.
The independent reviewer confirmed both roadmap findings closed.

The user separately approved the roadmap on 2026-10-30. Requirements and
roadmap approval must not be requested again. Initialization is complete;
the next named command is
`$gsd-discuss-phase 08 --ws cpu-bus-diagnostic-sdk-alpha`. No phase is complete;
archived 07-09 remains the last executed plan. The approved roadmap and handoff
are saved by the local commit titled `docs: create milestone v0.3 roadmap (3 phases)`.
Its cleanup removes the transient workstream argument file. No pending todos
exist to tag; the retained pacing seed is unmodified.

Read-only `init.phase-op --ws=cpu-bus-diagnostic-sdk-alpha 08` resolves Phase 08,
“ZIP and BIOS first play,” from the approved roadmap with no phase directory,
context or plans. This checks next-command routing without running discussion.
The saved-file, mapping, limited-content, installed consistency and local-input
checks pass. Context can be cleared in this checkout; ignored raw historical
evidence and private media references still need local retention.

## Earlier requirements checkpoint — superseded by approval above

The final document check covers the three specialist reports, requirements,
product/execution roadmaps, current state, methodology, preparation index,
supersession note and this validation note. It checks complete nonempty files,
trailing whitespace, newly added/changed local Markdown references and referenced
line targets, 12 unique proposed requirement IDs with matching explicit
unallocated traceability, and absence of prematurely allocated phase headings.
The existing `tools.public_content.scan_tree` is applied to just those files;
zero detector findings is a limited document-content result, not repository
history, rights, archive or publication clearance. Existing unrelated stale
historical links and immutable acceptance campaigns are not requalified.

Fresh final result: **11 documents, 47 local-reference checks, 12 unique
proposed requirements with matching unallocated rows, zero premature phases
and zero limited-content findings**. The private media reference, earlier
download receipt and convenient released core exist locally. Corrected
read-only initialization resolves **v0.3 / Ordinary ZIP play and Playstead
readiness**, the expected scoped paths and zero active phase directories.

Read-only `init.new-milestone --ws=cpu-bus-diagnostic-sdk-alpha` must resolve
v0.3 with its curated name, scoped paths and zero active phase directories.
The private ignored media reference and earlier public download receipt/core
remain local; check their existence without printing media paths or hashes.
No new ignored runtime evidence was produced by this step.

The next gate is the installed new-milestone workflow's instruction to
**“Present FULL requirements list for confirmation”**. Resume the exact current
command `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`, obtain approval
or adjustments to the saved requirements, then invoke the roadmapper and its
own approval gate. First execution numbering follows 07. Do not auto-chain
discuss/plan/execute. The transient `.planning/.gsd-ws-arg` is a saved routing
artifact of this active initialization, not an untracked runtime feature or
public release file; retain it until the workflow's roadmap-commit cleanup.

Context can be cleared in this checkout after the checked files are saved.
No agent remains unfinished. No game/GUI/build/sanitizer/hosted CI/release run,
public mutation or sibling edit occurred in this discovery turn. Existing user
edits to config/preparation, deleted root HANDOFF.json and untracked older
sibling notes/checkpoints stay outside the research/initialization commits.
