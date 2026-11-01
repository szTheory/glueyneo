# Phase 08: ZIP and BIOS first play - Discussion Log

> Human audit trail only. Downstream research/planning consumes 08-CONTEXT.md.

**Date:** 2026-10-30
**Phase:** 08 — ZIP and BIOS first play
**Areas discussed:** archive boundary/dependencies; selected layout and identity;
whole-ZIP handoff; firmware precedence; error/recovery/progress; player delivery;
documentation; proportional causal acceptance; actual frontend evidence and
replay cost (follow-up 2026-10-31).

## User direction and method

The user invoked `$gsd-discuss-phase 08 --ws cpu-bus-diagnostic-sdk-alpha`, then
asked to consider all relevant decisions through breadth/depth role analysis,
primary-source research, adversarial challenge and coherent one-shot
recommendations, and to auto-follow those recommendations. They reiterated the
small/flat dependency preference. That explicitly delegates the decisions;
no selection interview or ceremonial approval is needed. No individual option
below was presented as an answered user question. No `--auto`, chain setting,
runtime model config or permission policy was changed.

Read-only specialists considered archive/security/C ownership, BIOS/frontend/
player usability, and delivery/evidence/scope. The parent reconciled their
recommendations with approved requirements, prior progress contracts and actual
source. Delivery/evidence also independently reviewed the combined context.
Further fan-out stops when it cannot change a decision; no unrelated ecosystem,
3D engine, service or generic framework survey was useful for this phase.

## Archive boundary and dependency

| Option | Benefits | Costs / failure modes | Disposition |
|---|---|---|---|
| Extract owned ZIP32 logic and reuse already pinned zlib | Same admission path for importer/frontend; no new tree; native remains I/O-free | Own malformed-container checks, initialization and resource accounting | Selected |
| Small vendored archive utility | More container handling already implemented | New code/notices/updates, broader features; still needs profile/identity checks | Revisit only on a demonstrated unsupported selected-layout need |
| System libarchive or shell unzip | General archive support | Host availability, dynamic closure or subprocess authority; broad unused formats | Rejected for current scope |
| External conversion as the player route | Existing developer path | Leaves ordinary Load Content unable to satisfy the requirement | Keep developer tool, reject as final player path |

**Synthesis:** The pinned inflater already exists. Extract concrete memory
normalization and thin I/O consumers rather than add a dependency or rewrite
compression. Account for native copies/sprites and old-instance overlap as well
as archive limits. Reuse does not establish reentrancy; audit initialization.

**Adversarial cases:** central/local mismatch, ambiguous end records, arithmetic
overflow, overlapping/reused extents, unsafe or duplicate names, bombs, wrong
CRC/digest, truncated streams, allocation cleanup and unrelated entries. Preserve
full bounded decompression/CRC validation of extras instead of changing “ignore”
into “trust.” Unsupported features remain named refusals, not evidence that the
entire ZIP standard disallows them.

## Set recognition, aliases and identity

| Option | Benefits | Costs / failure modes | Disposition |
|---|---|---|---|
| Verified content matching against pinned profile metadata | Handles selected renamed members and inert extra revisions; stable normalization | Needs bounded candidate matching and explicit ambiguity policy | Selected |
| Exact basename/member-name table only | Existing simple implementation | Fails approved selected-layout usability and can misidentify renamed content | Rejected as sole identity |
| Filename/size/CRC-only admission | Cheap | Does not establish required bytes | Rejected |
| Universal clone/collection resolver | Wider collection compatibility | Search/ambiguity/resource obligations beyond target need | Deferred |

**Synthesis:** Treat names/metadata as hints, validate the bytes before transforms,
and require one resulting native image. Duplicate raw names and reused extents
reject. Distinct-name aliases can collapse only after full identity and byte
equality; conflicting candidates or distinct complete images reject. Native
identity follows normalized roles/profile/configuration, not ZIP order/name/
compression. Keep normalized load, state and progress contracts intact.

**Descriptor tradeoff:** The archive reviewer recommended supporting standard
ZIP32 bit-3 data descriptors, including signed/unsigned variants, to improve
ordinary ZIP interoperability. The current parser and preparation instead retain
a named refusal. The selected-layout requirement, security surface and evidence
need govern the final scoped decision in CONTEXT.md: do not add container
features solely to approximate a general archive utility. If required, validate
descriptor values and include its bytes in overlap checks with focused controls;
never infer validity from a successful inflate alone.

## Frontend handoff and firmware lookup

| Option | Benefits | Costs / failure modes | Disposition |
|---|---|---|---|
| Path-backed ZIP, block extraction, memory overrides for bin/GNMV | Whole multi-ROM archive and reliable content parent; preserves old buffered route when negotiated | Requires bounded reads/VFS and tested override fallback | Selected |
| Whole ZIP in memory, system-directory-only BIOS | Closest to existing input contract | Path may be null, so cannot guarantee adjacent fallback | Strongest alternative if actual path/VFS constraints require it |
| Add ZIP extension without extraction negotiation | Small diff | Frontend may send one extracted member | Rejected |

**Synthesis:** Fixed `neogeo.zip` in system directory first, then real content
parent only on genuine absence. Existing wrong/unreadable/incomplete system
candidate stops; no fallback to hide it or mixing members across copies.
Null system directory is not a path. GET_CONTENT_DIRECTORY refers to assets,
not selected game parent. No CWD/recursive search or archive-controlled paths.

Retain admitted MVS firmware roles for the sound/zoom scene. Missing SM1 in the
supplied board archive stays unresolved; no alternate BIOS, game M1, synthetic
SM1/table, download or silent weaker sound requirement. Existing normalized
legacy formats keep their narrower documented behavior. `.info` can list the
external archive as optional metadata with a raw-ZIP qualification, while the
runtime makes it mandatory for that mode; otherwise public GNFX/self-contained
GNMV would falsely require external BIOS. A presence indicator is no digest or
compatibility check.

## Failures, lifecycle and progress

| Option | Benefits | Costs / failure modes | Disposition |
|---|---|---|---|
| Stable cause/role taxonomy plus short remedy, frontend message and logger fallback | Player can recover; testable CLI/adapter consistency | Must bound copy and verify actual frontend visibility | Selected |
| Generic false/log-only failure | Minimal implementation | Repeats the user's unexplained failed load | Rejected for pinned RetroArch acceptance |
| Silent firmware fallback, zero-filled substitute, automatic retry | Appears convenient | Conceals wrong media, changes machine, obscures first fault | Rejected |

**Synthesis:** Native replacement atomicity and frontend reload recovery are
separate. Preserve a live native instance on rejected replacement; do not claim
RetroArch revives one already unloaded. Verify a later good load and unchanged
save/state/archive bytes after failure. Runtime first fault is bounded and shown
once. Use isolated progress directories/sentinels for tests. File renames may
change frontend progress association despite identical native media; docs must
explain that without inventing save migration.

**Interface limits:** SET_MESSAGE_EXT/legacy notification and GET_LOG_INTERFACE
are optional. Test what pinned RetroArch actually presents; do not claim every
frontend can show the same error. Never interpolate archive strings or private
paths/hashes into public messages.

## Delivery and documentation

| Option | Benefits | Costs / failure modes | Disposition |
|---|---|---|---|
| Small player archive from existing qualified platform install | Clear core/info/notices selection; no SDK build for player | Exact new asset/member/manifests must participate in current protected flow | Selected |
| Existing SDK archive with exact extraction instructions | Fewest pipeline changes | More player navigation and wrong-member risk | Fallback only for concrete existing-pipeline constraint |
| New installer/updater/service | Could automate more UI | Another lifecycle/dependency/security surface | Deferred |

**Synthesis:** Same source/build tree/version authority and release workflow,
matching basename for core and `.info`, truthful runtime version/extensions,
notices and manifest identity. Short README links a practical guide for install,
BIOS placement, supported ZIP, P1 controls, SRAM/state differences and failures.
No private paths, media, local identities, captured gameplay or broad claims.

Early useful Phase 08 release still occurs through separately invoked shipping.
Preserve protected current-source checks, independent review, sanitized intended
public tree, staged complete manifests, downloaded consumers and anonymous
published verification. This discussion does not run a release or make Phase 10
download-to-play proof complete. Public v0.2.3 retains its prior identity.

## Causal acceptance and cost

**Selected approach:** Extend existing public synthetic parser/mutation/fuzz,
callback, native safety and installed package consumers. Add test-only synthetic
catalog data without admitting artificial firmware/game payloads in production.
Cover lookup precedence, null paths, callbacks/fallbacks, verified aliases,
ambiguous/corrupt/oversized archives, cleanup and good-load-after-failure.

The actual changed ZIP route must preserve the accepted finite first-character
Mission 1 opening controls, scrolling/composition and representative sound in
pinned RetroArch on the exercised macOS arm64 host. Reuse existing causal
observations/controls and appropriate unchanged evidence. A title screenshot,
metadata/dynamic load, public fixture or nonzero samples cannot establish that
commercial behavioral claim. Exact selected payload integrity and memory peak
remain unknown until later authorized work.

Keep private inputs/outputs local; automate observable claims, with voluntary
ordinary play rather than recurring human forms/UAT. Measure added CI cost,
reuse consumers and serialize shared output-tree rebuilds. Missing required
media blocks only its claims, not independent implementation/tests/docs. Do not
manufacture a pass or expand a campaign merely to fill a receipt.

## Sources and transfer limits

The canonical context records full repository paths and primary URLs. Sources
include pinned libretro header semantics, PKWARE APPNOTE 6.3.10 (2022-11-01),
the zlib raw-inflate manual, official core-info example and FBNeo documentation
as an analogy for BIOS metadata/runtime mismatches. The manual fetched as 1.3.1
does not identify the pinned source version. Browser fetch of the immutable
libretro URL failed; the matching local header was read. Moving examples/docs
are design references, not actual frontend or hardware qualification. No
upstream source was copied into production and no new license claim is made.

## Agent discretion and remaining unknowns

Planning chooses concrete helper boundaries/names, tested VFS fallback,
notification copy, candidate bookkeeping, measured bounds, first-play file
layout and proportional checks. Reopen only on evidence changing those choices;
missing SM1 is a media prerequisite, not architecture authority.

No new preference correction was needed in METHODOLOGY.md: the supplied method
and dependency preference are already recorded there. This invocation's all-area
delegation is recorded here and in CONTEXT.md.

## Deferred ideas and boundaries

Last Blade 2 runtime/match/progress remains Phase 09, complete downloaded-player
proof/provider handoff Phase 10, and actual Playstead code separate consumer work.
Universal archives/sets/BIOS, P2, memory cards, new GUI, full-game/hardware claims,
general progress migration and speculative performance work remain deferred.
There were no matching pending todos.

## Workflow and validation record

Installed OpenGSD proved `@opengsd/gsd-core` version 1.19.0 and resolved Phase 08
with no directory/context/SPEC/plans/checkpoint initially. No discuss hooks or
matching todos were active. Runtime warns that locally edited model config is
newer than baked static agents and that project config takes precedence over
global model defaults. Parent model/configuration was retained; specialist
dispatch used the installed role model/effort resolver explicitly. No runtime
reinstall or user config edit was necessary for discussion.

No build, emulation, actual RetroArch run, hosted CI, release or network mutation
ran. [08-DISCUSSION-VALIDATION.md](08-DISCUSSION-VALIDATION.md) records the passing
saved-reference/link/privacy and installed scoped state/next-step checks, retained
failed attempts and local-evidence availability. Existing user edits and
unrelated older checkpoints remain outside the context/state commits.

## Independent combined review and resolution

The delivery/evidence reviewer found no blocking scope contradiction. Retaining
the bit-3 refusal until selected-layout preflight demonstrates a need avoids
unjustified parser breadth; the context now explicitly carries that preflight
and the required descriptor validation if needed. Alias equivalence was checked
and retained. One wording gap was repaired: an older accepted baseline can
supply raw inputs or a comparison, but an old GNMV run cannot qualify the new
ZIP/BIOS/frontend route. Missing SM1 and missing zoom data remain separate
prerequisites for the accepted sound and composition claims. No runtime result
was inferred from this review.

## Follow-up: Actual frontend evidence and replay cost (2026-10-31)

| Option | Description | Selected |
|--------|-------------|----------|
| Ten cold actual RetroArch cases plus the existing replay cache | Keep every right/left/fire/combined/scroll action/control case as an actual pinned RetroArch ZIP/BIOS run. Let the identity-bound checkpoint cache accelerate only the later direct-core visual comparison; audio stays cold. | ✓ |
| One cold actual ZIP/BIOS seed plus fresh RetroArch state branches | Could remove repeated pre-action guest frames if every branch still runs in pinned RetroArch with the same ZIP, BIOS, core, configuration and input history, then proves restore and full predicate equivalence. This is a new, unmeasured harness route. | |
| Use the current direct-core GNMV branch as actual ZIP acceptance | Rejected: it loads normalized GNMV through fixed callbacks, not the actual RetroArch frontend or ordinary ZIP/BIOS route. It cannot replace actual audio, notifications, recovery or memory evidence. | |

**User's choice:** The user directed broad role analysis, one-shot recommendations and automatic adoption of the coherent recommendation. The selected path is the existing ten cold actual frontend cases, with the current cache restricted to post-hoc visual replay verification.

**Notes:** The primary implementation review found `qualify_local_boot.py::run_active_scene_frontend` launches `smoke.run_mvs_active_scene` for each action/control case before invoking `ReplayCheckpointSession`. The cache runs a separate child that loads normalized GNMV through direct core callbacks, binds reuse to core/bundle/implementation/frame/effective input prefix, and falls back cold when it cannot restore. Audio replay bypasses the cache. Thus the measured 78.661-second cold versus 4.466-second restored comparison is a verifier replay measurement, not a reduction in actual RetroArch runs. The estimated 9–14 minute full campaign remains an estimate, not a measured run.

The alternative actual-frontend branch route could preserve the claim only with new work: each branch would still need real ZIP/BIOS content and the pinned frontend, a positive restore/frame witness, exact identity and pre-action input-prefix binding, the full required horizon, and a cold-versus-branch control. Audio, invalid-BIOS notification/retry, recovery/sentinel and memory evidence remain separate unless proven through that exact route. Libretro documents serialization as optional core-owned state; its replay/netplay guidance does not itself establish this harness's equivalence. A possible RetroArch NCI route is UDP-based and adds a control endpoint, so its pinned-build binding/isolation would need review before use.

The established MSX input pair includes the pinned main BIOS, SM1 and zoom roles, superseding the earlier missing-SM1 note for that exact pair. Its prior Phase 08 report still cannot close current acceptance because the report exceeded its size limit and its core identity is stale; one fresh source-bound report remains required. This discussion started no frontend or test campaign.

**Role synthesis:** Core/state completeness, frontend ownership, deterministic replay, output-oracle ancestry, host reliability, safety and campaign cost all support keeping the actual frontend path cold. The strongest alternative is a new actual RetroArch branch prototype if a measured cost blocker remains. Do not infer that the current direct-core cache is that prototype.

**References:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md`, `phases/08-zip-and-bios-first-play/08-06-PLAN.md`, `08-VERIFICATION.md`, `tools/mvs/frontend_replay.py`, `tools/mvs/qualify_local_boot.py`, `src/libretro/libretro_core.c`, `third_party/libretro/libretro.h`; [Libretro core development guide](https://docs.libretro.com/development/cores/developing-cores/), [RetroArch Netplay documentation](https://docs.libretro.com/development/retroarch/netplay/) and [RetroArch Network Control Interface](https://docs.libretro.com/development/retroarch/network-control-interface/) (checked 2026-11-01 UTC; live docs are design references, not project acceptance evidence).

**Deferred idea:** Revisit a new actual-frontend state-branch harness only if a concrete host-cost blocker remains and bounded cold/branch parity evidence can be gathered without changing frozen predicates. No new dependency, UDP endpoint or acceptance downgrade was selected.
