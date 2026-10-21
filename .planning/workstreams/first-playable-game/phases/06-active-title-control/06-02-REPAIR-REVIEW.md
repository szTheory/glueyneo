# Phase 06 Plan 02 recovery repair review

Status: in progress. This record covers independent review inside the authorized
execute step; it is not a named whole-phase review or acceptance verdict.

## CPU repair

Independent read-only review found no confirmed NEG memory decoding, arithmetic
or table-timing defect. A Warning identified missing auto-update odd-address
and predecrement callback-failure coverage. Original regressions were added for
word/long postincrement and predecrement vector-3 boundaries and predecrement
read failure. These pin the owned callback contract, without claiming physical
68000 partial-instruction chronology. The counter boundary uses a full-width
assertion. Parent inspected the new coverage. A separate integration recheck also found
no remaining issue and independently reran the four selected CTests successfully;
the CPU source, private-state identity and manifest hashes match.

The retained source-identity failures were reproduced. Both state inventories
already contain the reset-signal field; the diagnostic mentioning its removal
belongs to the self-test mutation, not a missing current field. The supported
identity refresh preserves field metadata and historical receipts. Current
CPU/inventory selections pass 4/4; the full owned-debug suite passed 72/72
before the subsequent acceptance-observer repair. ASan/UBSan CPU semantic
selection passed 1/1. Runtime repair and identity refresh are committed in
`979d1da6`. Earlier failed outcomes remain retained.

## Native evidence review

Independent review identified the following acceptance blockers. Synthetic
suite success did not establish private-game acceptance.

| Finding | Required repair | Disposition |
|---|---|---|
| R6N-01: stationary pixel differences can pass scroll | Require coherent horizontal background feature translation over timed observations; reject stationary differences and recoloring | Repaired; independent re-review passed |
| R6N-02: combined input ignores its movement-only control | Compare matched held captures against that control, including a distinct fire effect | Repaired; independent re-review passed |
| R6N-03: zero minima can pass stationary evidence | Positive typed bounded minima and meaningful observation counts | Repaired; independent re-review passed |
| R6N-04: movement uses only endpoint color centroid | Matched T0, tracked actor features and multiple movement observations | Repaired; independent re-review passed |
| R6N-05: a colored pixel can stand in for a projectile | Separated component trajectory, no-fire contrast and post-release absence | Repaired; independent re-review passed |
| R6N-06: action can occur outside observed interval | Validate held/release capture coverage before execution | Repaired; independent re-review passed |
| R6N-07: acceptance script is absent from code binding | Bind and freshness-check evaluator source identity | Repaired; independent re-review passed |
| R6N-08: color diversity alone cannot prove composition | Explicit frozen visually reviewed region references, with independent board regressions and causal checks; no hardware-truth claim | Repaired; independent re-review passed |

Independent repair re-review found one additional composition reference reuse
case. A new mutation reproduced it, and the validator now rejects relabeling
the same captured patch under both claims. Public regressions also cover
translated facing reflections, an in-place reflection and a larger firing
component excluded from actor tracking. Distinct tied best vectors remain
unknown. The scoped re-review is clean and independently reran the registered
import-contract CTest successfully. Native scene acceptance remains separate.

## Scene recovery

Direct inspection identified the earlier candidate as tutorial output and the
later screen as character selection. The retained tighter-grid experiment
therefore targeted the wrong semantic interval and remains failed historical
evidence. A bounded configurable calibration window was added with malformed,
order, count and horizon controls. Current ordinary first-character
confirmation reaches the opening on-foot Mission 1 scene. All exploratory
native action runs complete, and their images were inspected for movement,
projectile travel/release, combined input and background displacement. These
are calibration observations, not frozen fresh-pair acceptance. Exact input,
image and invocation identities remain in ignored local evidence.

The first capture-window test run produced parser/signature errors and is not
valid RED evidence. A corrected acceptance assertion was replayed against the
retained pre-change source and classified RED_EVIDENCE_OK. That replay followed
the implementation draft; it does not retroactively establish chronological
TDD. Both reports remain retained. The focused post-change checks passed.

Native acceptance, Plan 02 completion, Plans 03/04 and named verification remain
pending. No requirement is closed by these observations.


## Release-absence repair regression

Requiring an actor before classifying projectile components exposed a concrete
release regression: a missing actor could suppress a still-present projectile
and falsely pass absence. A public mutation reproduced the false pass with a
projectile remaining in both post-release samples; its RED evidence was
classified RED_EVIDENCE_OK and committed in `ef06f6fa`. The predicate now
requires tracked actor presence in every post-release observation before it
can establish absence. All twelve focused Phase06 Python methods pass, and an
independent diff-only re-review reran the registered import-contract CTest
successfully (1/1), with no remaining issue in this repair. This guard changes
acceptance logic only; the native runtime is unchanged. The evaluator identity
is rebound before freezing any acceptance contract.
