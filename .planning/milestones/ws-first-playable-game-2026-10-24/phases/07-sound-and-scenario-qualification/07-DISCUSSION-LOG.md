# Phase 07: Sound and Scenario Qualification - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution
> agents. Decisions are captured in `07-CONTEXT.md`; this log preserves the
> alternatives and review rationale.

**Date:** 2026-10-23
**Phase:** 07-sound-and-scenario-qualification
**Areas discussed:** Continuous native sound and frontend delivery; original
public sound fixture and signal oracles; selected-scene music/effects evidence;
instance isolation and proportionate qualification.

## User Direction and Method

The user invoked `$gsd-discuss-phase 07 --ws first-playable-game`, then explicitly
requested consideration of all relevant decisions through specialist fanout,
primary-source research, adversarial comparison and coherent recommendations to
follow automatically. They reiterated the preference for smaller, flatter
dependencies and understandable owned/copied code when justified. These
instructions supersede the default questionnaire for this discussion; no
questions or individual option selections were fabricated.

The installed runtime identified as `@opengsd/gsd-core` 1.18.0, discuss mode.
Phase07 had no context, plans, SPEC, interrupted discussion or blocking handoff.
No matching todos or active discuss:pre hooks were found. Current scope,
methodology/development policy, dated preparation provenance and the three prior
workstream contexts informed the review. Historical workflow machinery was not
resumed. Existing unrelated configuration/preparation/handoff edits were left
outside this work.

Three independent `gsd-advisor-researcher` tasks covered sound contract,
private frontend sound evidence, and qualification/isolation. A fourth task
challenged the combined recommendations. Their roles were read-only. Source
inspection and online primary references informed decisions; no runtime tests,
game launches, audio captures or playback qualification were performed during
discussion. Research is not execution evidence.

## Continuous Native Sound and Frontend Delivery

| Option | Benefit and cost | Selected |
|--------|------------------|----------|
| Native high-rate chip triplets, each host mixes/resamples | Maximizes host flexibility; duplicates routing/conversion and evidence across consumers | |
| Shared native 48 kHz S16 stereo, chip-domain qualification observations | One deterministic C-consumer/adapter contract; owned mixer/converter needs justified signal, phase and capacity tests | Yes |
| New audio framework or replacement chip engine | Could provide broader features; adds dependency/build/audit surface without a demonstrated blocker | |

**User's choice:** Delegated adoption after research and synthesis.

**Recommendation:** D7-01 through D7-05. Keep admitted pins and the private C++
exception; add ordinary native audio used by the adapter. Preserve existing
unsized struct layouts with a separate/versioned additive contract and preserve
silent GNFX v1. Own deterministic conversion locally by default. Specify gains,
channel routing, clipping, anti-aliasing, persistent phase/history, buffers,
discard/partial-error semantics and bounded callback consumption.

**Adversarial finding:** The current adapter's 800-frame buffer is insufficient
for nominal MVS output at 48 kHz: 202,752 / 12,000,000 * 48,000 = 811.008 frames.
Actual safe capacity also depends on execution overshoot and converter state.
Rounding at each frame causes drift; dropping native samples can alias. These
are planning constraints, not measured runtime repairs or acceptance results.

**Strongest alternative / reopen trigger:** Expose native-rate output if a real
consumer needs it or the shared converter fails concrete quality/maintenance
requirements. No raw-chip public ABI is selected now.

## Original Public Sound Fixture and Signal Oracles

| Option | Benefit and cost | Selected |
|--------|------------------|----------|
| Add a host-generated tone to GNFX | Quick visible demo; bypasses the production MVS/Z80/YM integration and changes accepted silent semantics | |
| Source-built original MVS guest through production main-command/Z80/YM paths | Exercises the actual machine seam using original programs and samples; needs small fixture setup and independent expectations | Yes |
| Full Neo Geo homebrew suite/toolchain | Broader test content; introduces disproportionate tools, fixtures and scope | |

**User's choice:** Delegated adoption after research and synthesis.

**Recommendation:** D7-06 through D7-08. Preserve GNFX and add a separate original
MVS sound workload shared by native and libretro consumers. Explicitly identify
first-party fixture launch/BIOS semantics, with no production-BIOS claim. Prove
sustained and command/input-triggered signals with justified timing, spectral
or envelope, routing, amplitude and continuity expectations and meaningful
wrong/silent controls. Select FM/SSG and ADPCM-A/B cases from the actual fixture
and scene workload, reusing admission evidence where directly useful. Unused
families can retain bounded admission/unknown status; neither full conformance
nor all four families in a new guest is a prerequisite.

**Adversarial finding:** Direct YM writes from the test harness can generate
convincing output while bypassing a broken guest command path. Nonzero counts,
hashes, RMS and whole-waveform differences can pass DC, noise or incorrect
sound. Component/seam expectations and controlled mutations must distinguish
those failures. A public synthetic result never closes the private-game claim.

**Strongest alternative / reopen trigger:** Use direct register/component
stimuli for focused chip checks, while retaining guest execution for integration.
Expand the original guest only when a required family/event lacks meaningful
coverage or selected-game traces contradict its assumed sufficiency.

## Selected-Scene Music, Effects and Actual Frontend Evidence

| Option | Benefit and cost | Selected |
|--------|------------------|----------|
| Callback harness and non-silent native PCM alone | Cheap and repeatable seam evidence; cannot establish actual RetroArch or audible representative game sound | Component evidence only |
| Same accepted scene, controlled sound pairs, actual pinned RetroArch receipt and enabled playback path | Reuses scene/input/source bindings and automates causal checks; must distinguish capture stages and residual claims | Yes |
| Mandatory new OS loopback/capture stack or recurring manual gameplay | May add downstream or semantic evidence; adds permissions, platform tooling or user toil even when unnecessary | |

**User's choice:** Delegated adoption; apply standing PROJECT-D-45 automation and
minimum useful human handoff policy.

**Recommendation:** D7-09 through D7-12. Keep the first-character Mission1 opening,
ordinary boot path, existing controls/visual criteria and original slowdown where
modeled. Establish music and firing effects during movement/scrolling; movement
itself need not make a sound. Use matched common-history fire/omit-fire/release
comparisons, predeclared emulated-time windows, corroborating guest/chip events
when needed, and separate actual frontend evidence. Document missing behavior.

**Adversarial finding:** RetroArch v1.22.2 sends recording data before device
flush; its batch callback can return processed frames while the playback path
does not deliver them. A WAV or configuration text alone cannot prove device
output or recognizable music/effects. Muting a downstream stage need not make
a pre-device capture silent. Bind controls to the stage they observe.

**Residual handling:** First attempt available automation. Process-scoped OS
audio capture can be considered if needed and already available; no new driver
or permission change is selected by default. If a specific required literal or
semantic audibility claim remains unproved, retain unknown/human-needed status
and request only the minimum purposeful listening observation. Adequately
machine-covered criteria close without ceremonial confirmation. This is not a
decision to require human UAT or to weaken SND-04 to nonzero bytes.

**Strongest alternative / reopen trigger:** A narrow listening check is useful
only where the automated route cannot resolve the remaining required claim.
Further OS capture tooling needs a concrete evidence gap and proportionate cost.

## Deterministic Isolation and Proportionate Qualification

| Option | Benefit and cost | Selected |
|--------|------------------|----------|
| Equal frame/call counts or requested budgets, hash-only output | Simple; can hide instruction overshoot, timing shifts, omitted channels and shared state | |
| Matching actual emulated boundaries, distinguishable isolated baselines and repeat/partition/interleave/concurrent native runs | Directly exercises API-06 and shared consumer behavior; requires explicit event timing, audio concatenation and state inventories | Yes |
| Broad new concurrency/test/CI framework | More configurations and orchestration; little additional scoped fault value by default | |

**User's choice:** Delegated adoption after research and synthesis.

**Recommendation:** D7-13 through D7-16. Match actual cumulative execution/event
boundaries and input histories; compare guest, video, audio counts/samples and
conversion state. Prove independent overlapping native instances with distinct
buffers and one execution thread per instance; no libretro/shared-instance
reentrancy or snapshot claim. Cover lifecycle/failure leakage and affected
sanitizer/fuzz boundaries. Extend existing clean-tree/public fixture and real
consumer paths, retain installed static/shared C and diagnostic regressions,
and keep CI proportional. Private scenario identities and all derived output
stay local.

**Adversarial finding:** A private replay can retain correct pixels/PCM while
being stale for the core, evaluator or configuration. Bind relevant identities
and reject changes during acquisition through existing freshness mechanisms;
do not invent another receipt/permission framework. No result is promoted from
synthetic or emulator-differential evidence to hardware/game truth.

**Strongest alternative / reopen trigger:** Additional lanes, dependencies,
or stress breadth require a distinct demonstrated fault class or consumer need.
An unavailable race tool stays unknown; it does not excuse missing behavioral
instance comparisons or establish universal thread safety.

## Agent Discretion and Convergence

The user delegated exact additive API shape, converter implementation, original
fixture bytes, focused family coverage, schedules/windows, limits and commands
to downstream research/planning within the captured boundaries. The adversarial
pass identified no need for a new product capability or dependency. Its material
corrections were incorporated into the canonical context. The final independent
read-only review passed with no planning blocker; its clarification that family
coverage follows actual workload was also incorporated. Confidence is high in
the inspected delivery,
capacity, ABI and evidence gaps; medium in eventual fixture/converter sufficiency;
game-driver semantics and installed device behavior remain execution questions.

Further discussion stops when a concern has a concrete falsifiable validation
path; filter design and actual sound-driver diagnosis belong to the next steps.
The discussion does not authorize auto-advancing to those named steps.

## Document Verification

The first document-check invocation failed with `KeyError: 'outcome'`: the
one-off checker expected the high-level scanner result shape from the lower-level
`scan_tree` helper. The helper returns `findings`; the checker was corrected to
assert that this list is empty. No document criterion, runtime behavior or
scanner rule was weakened. Subsequent checks cover required sections, unique
decision IDs, all six requirement references, existing local canonical paths,
whitespace/privacy boundaries and the repository content scanner. This is
document validation only, not sound or game qualification.

## Deferred Ideas

Public snapshots and durable saves, additional titles/profiles/platforms,
full-game and silicon/analog fidelity, chip replacement/C port, generic audio
frameworks, intra-machine threading and speculative optimization remain deferred.
OS capture is optional tooling for a concrete residual, not a product milestone.

**Next named step:** `$gsd-plan-phase 07 --ws first-playable-game` after the user
continues. No implementation plan or runtime qualification was completed here.
