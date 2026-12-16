---
phase: "07"
phase_name: "Sound and Scenario Qualification"
project: "Glueyneo"
workstream: first-playable-game
generated: "2026-10-24"
status: provisional
scope: "Provisional development-efficiency extraction through Plan07-05; current acceptance is owned by07-UAT.md"
counts:
  decisions: 4
  lessons: 9
  patterns: 3
  surprises: 3
missing_artifacts: []
tags: [emulator-development, developer-efficiency, headless, shared-desktop, deterministic-replay, libretro, frontend-integration, audio, evidence-provenance]
---

# Phase 07 Learnings: Sound and Scenario Qualification

This is an interim extraction requested during execution, focused on development
efficiency. All seven execution plans are complete, and the subsequent bound
listening observation closes the physical sound residual in07-UAT.md. This
extraction remains provisional pending milestone reconciliation. The source artifacts own current implementation and
acceptance. Stable item IDs support later cross-project search; retain IDs for
unchanged items when this file is regenerated. No sibling emulator has been
inspected or changed for this extraction.

## Measured observations

| Operation | Observed wall time | Desktop use | What it establishes |
|-----------|--------------------|-------------|----------------------|
| Fresh actual frontend campaign: one audio tracer plus ten visual roles, six captures per visual role | Approximately24minutes | Repeated foreground windows | Actual recorder/adapter/route and complete current-source visual integration at the acquisition identity |
| Reevaluate those sixty saved PNGs with original transfer bindings and current pixel predicates | 4.31seconds initially; 4.01seconds after final route changes; 4.295seconds after PCM replay extension | None | Retained visual diagnosis, with no native execution or refreshed device observation |
| Reimport and replay the saved actual audio trace through the real libretro core, comparing every PCM byte and bound full RGB | 58.005seconds | None; no audio playback | Complete callback-stage transfer agreement at an actual completed frame endpoint |
| Reevaluate saved normal/action audio windows after the entry/fire-selector repair | 0.825seconds initially; 0.923seconds after final diagnostic CLI changes | None; no native execution or playback | Recorded frame/chip/window alignment; omission-control qualification remains pending |

These are different operations, not interchangeable acceptance tests or a claimed
emulator speedup. They are single local development observations, not a repeated
benchmark distribution, portable performance guarantee or measured total time
saved. Exact media, build hashes, captures, PCM and derived features stay ignored.

**Source:** [07-05-CHECKPOINT.md](07-05-CHECKPOINT.md), implementation commits
`61fceea0` and `f0b9a560`; the actual accepted Task01 acquisition used source
`9f965b61`. The checkpoint retains failed attempts and test denominators.

## Decisions

### GN-DEV-D001 — Use the cheapest check that can decide the current claim

Default to native tests and actual libretro callbacks for core behavior, retained
capture evaluation for pixel-predicate diagnosis, targeted actual frontend runs
for recorder/route seams, and a full affected campaign at integration boundaries.
The maintained frontend command exposes separate tracer and audio-control-matrix
modes, each stopping before the ten graphics boots. Diagnostic success keeps
full-scene and visually dependent causal outcomes open.

A later execution recovery removed an unnecessary desktop-plan dependency from
public installed-consumer/fuzz work. OpenGSD now schedules those independent
artifacts together and joins both before final claims. Keep the DAG about actual
inputs; a resource wait should not become a whole-project wait. The clean public
entrypoint also has explicit `--clean --headless` scope with no device evidence.

**Rationale:** A sound experiment previously triggered ten foreground visual
boots. Much of that work could not explain the first sound failure. The user
reported that the recurring windows disrupted normal computer use.
**Transfer:** Applies to emulator projects that can expose deterministic input,
video and PCM through an ordinary core interface; implement the seam appropriate
to each core rather than assume Neo Geo schedules or fixtures apply.
**Source:** [development contract](../../DEVELOPMENT.md#headless-development-and-shared-desktop),
[07-05 checkpoint](07-05-CHECKPOINT.md); `7ee029f8`, `61fceea0`.

### GN-DEV-D002 — Keep retained acquisition and current evaluation separate

Preserve original capture/input/configuration/source bindings. Write current
evaluation as a separate ignored result. The offline lane explicitly reports
`new_frontend_observation=false` and `device_evidence=not-refreshed`.

**Rationale:** A new evaluator should be able to reproduce and fix a predicate
bug from old pixels without launching the desktop or relabeling old device
observations as new. Live replay still requires current implementation identity.
**Transfer:** Useful for any emulator trace, screenshot, PCM or regression corpus;
retain baseline provenance and reject corruption. Replay agreement is correlated
core evidence and does not establish renderer correctness or silicon truth.
**Source:** [07-05 checkpoint](07-05-CHECKPOINT.md),
[frontend replay](../../../../../tools/mvs/frontend_replay.py); `61fceea0`, `f0b9a560`.

### GN-DEV-D003 — Reuse local headless interfaces before introducing infrastructure

Use the existing C/libretro harness first. Keep Docker as a possible Linux build
or CI-isolation option; do not introduce a container, display server, capture
driver or new dependency merely to avoid the current desktop loop.

**Rationale:** Existing headless execution already reaches guest video and PCM.
Docker Desktop runs Linux containers in a Linux VM, which cannot establish this
pinned macOS app/CoreAudio route. A null driver also changes the route measured.
**Transfer:** Containers may be valuable for Linux parity or reproducibility;
measure their actual benefit and host cost. This decision does not reject them
for workloads that need that isolation.
**Source:** [development contract](../../DEVELOPMENT.md#headless-development-and-shared-desktop),
[Docker platform isolation](https://docs.docker.com/faqs/platform/), consulted2026-10-24.

### GN-DEV-D004 — Treat desktop availability as a resource constraint

Explain the missing integration fact and expected window count/duration before
another foreground campaign, and establish that the shared desktop is available.
Do not silently launch a GUI after a headless failure.

**Rationale:** Authorization to execute a phase does not make the user's keyboard,
focus and display continuously available. A temporary keep-awake assertion cannot
unlock a session or make a foreground test non-disruptive.
**Transfer:** Applies to local GUI, gamepad, audio-device and browser tests that
share a developer's session. Continue independent headless work while waiting.
**Source:** [development contract](../../DEVELOPMENT.md#headless-development-and-shared-desktop),
[07-05 checkpoint](07-05-CHECKPOINT.md), user direction2026-10-24.

## Lessons

### GN-DEV-L001 — A small recorded repro can replace repeated acquisition during diagnosis

The combined movement/fire predicate failed after a long real campaign. A saved
pair reproduced the failure in under a second. Tied direct pose matches were
resolved only by agreeing independently unique intermediate paths, preserving
thresholds and required observation counts. Fresh actual acceptance later passed.

**Context:** The narrow private repro came first; the maintained all-capture lane
then made that technique reusable. Start with the smallest decisive repro, then
promote recurring diagnostics into maintained tooling.
**Source:** [07-05 checkpoint](07-05-CHECKPOINT.md); RED `dfd91843`, GREEN `b84cb2f5`,
maintained offline route `61fceea0`.

A later single authorized audio window passed real capture/route/replay checks,
but retained-window analysis found that an earlier A-button menu confirmation
was counted as another firing onset. The selector now uses the frozen firing and
release windows with the existing64-frame allowance, retaining ambiguity as
failure. Original synthetic menu/fire controls and the exact saved stream verify
the repair without another foreground run. Audio analysis keeps old producer
identity and current evaluation separate.
**Additional source:** `128469c8`, `580ba07e`, [07-05 checkpoint](07-05-CHECKPOINT.md).

### GN-DEV-L002 — Complete PCM equality needs a demonstrated common stage and endpoint

Frontend batch acceptance, recorded callback PCM, resampled output, active device
route and heard/recognizable sound are distinct. The pinned recorder sees callback
PCM before mute/resampling/device flush. Full-byte comparison became justified
only after metadata/adapter totals and headless replay established complete
same-rate callback bytes ending at an actual completed frame boundary.

**Context:** Bind input history, stage, format, sample counts, converter, contracts
and implementation identities; reject truncation or a partial final batch.
Muted/disabled-route recording must have expectations appropriate to its measured
stage. The current device-control experiments and recognizability remain pending.
**Source:** [07-05 plan](07-05-PLAN.md), [07-05 checkpoint](07-05-CHECKPOINT.md),
[07-02 summary](07-02-SUMMARY.md); `e49840bc`, `f0b9a560`.

### GN-DEV-L003 — Isolate the first seam before expanding the matrix

The visual-first runner could spend eight successful visual acquisitions before
failing without ever reaching its first audio tracer. Audio-first ordering and
an explicit audio-only option make recorder/route faults reachable independently.

**Context:** Keep failed captures. Unit/synthetic controls precede real acquisition;
passing a tracer still does not complete the larger integration matrix. The
normal sound pair is checked for exact common music before muted/disabled
windows are opened; an unknown-music control requires that early stop. Changing
execution order does not relax the frozen acceptance thresholds.
**Source:** [07-05 checkpoint](07-05-CHECKPOINT.md); `aaf43548`, `07bc1dee`, `61fceea0`.

### GN-DEV-L004 — Separate development latency from emulator performance

The user heard sound and later reported much better smoothness. The current
observation build is Debug. Those facts do not identify contention, converter
cost, host pacing or emulated hardware slowdown as the cause.

**Context:** Record configuration and representative profiles before optimizing;
keep emulated time distinct from host pacing, and avoid heavy parallel builds
while measuring live pacing. A four-second image evaluation measures neither FPS
nor audio latency.
**Source:** [07-05 checkpoint](07-05-CHECKPOINT.md),
[development contract](../../DEVELOPMENT.md#headless-development-and-shared-desktop),
[07-01 summary](07-01-SUMMARY.md).

### GN-DEV-L005 — Recompute derived bounds when the supported CPU subset grows

The original audio proof used RESET's132-clock maximum and131-clock excess.
Current immediate DIVS costs160 clocks. A valid frontend control exposed the
stale derived check; an original worst-case CPU regression and independent source
audit establish159-clock excess. Recomputed capacity stays812 stereo frames.
The parser's boundary tests accept159 and reject160; emulated timing and sound
criteria are unchanged. Historical failed receipts remain failed.

**Transfer:** Audit secondary assumptions in audio/video/event consumers whenever
an emulator admits instructions or timing behavior. A green chip test alone does
not prove that a downstream bound still covers the current ISA. Bind mathematical
capacity proofs to exercised current-model maxima, and distinguish those bounds
from hardware truth.
**Source:** [current CPU subset](../../../../../experiments/owned_cpu/SUBSET.md),
[original timing regression](../../../../../tests/owned_cpu/test_semantics.c),
RED2dd4208c, repair77b40d33 and [Plan05 checkpoint](07-05-CHECKPOINT.md).

### GN-DEV-L006 — A matching scene origin does not imply a common input prefix

Two actual frontend recordings reached the same active origin, and their selected
music windows had aligned clocks/sample boundaries and non-silent output. Earlier
menu inputs were sampled on different guest frames, so complete music PCM differed.
A saved-data diagnosis established this without reopening the game. No PCM-offset
search, threshold relaxation or favorable rerun was used to manufacture equality.

**Recommendation:** Establish one exact sampled boot/menu prefix before the causal
branch. Prefer evaluating existing frontend input-replay support with a small
original fixture before designing another subsystem. The pinned app exposes replay
CLI options. The focused debug subsequently proved bounded BSV1 zero-state input
transport in the actual pinned app using an original query fixture: both4500-frame
branches matched all16 requested joypad IDs, shared the complete boot/menu prefix
and differed only on the intended60 firing frames. A separate12-frame real
Glueyneo adapter callback check passed. These establish input transport and core
callback behavior; actual selected-game Cocoa/device control acquisition remains
pending. Headless callbacks remain the
default development loop, while actual route/device evidence has separate value.
**Transfer limit:** Input file formats, reset behavior, callback order and state
requirements must be proved for each frontend/core. This is no claim of public
snapshot or replay compatibility.
**Source:** [Plan05 checkpoint](07-05-CHECKPOINT.md);
[RetroArch1.22.2 CLI source](https://github.com/libretro/RetroArch/blob/v1.22.2/retroarch.c#L6262-L6288),
[legacy input handling](https://github.com/libretro/RetroArch/blob/v1.22.2/input/bsv/bsvmovie.c#L468-L490),
read2026-10-24; [debug record](../../../../debug/resolved/phase07-frontend-input-prefix.md).

### GN-DEV-L007 — Prove frontend replay startup and every sampled query

The pinned frontend queues CLI replay startup after its first guest frame. The
bounded producer therefore requires a neutral first acquisition frame and emits
replay records for the remaining frames. A32-frame actual-app query-fixture probe
confirmed this source-qualified mapping across all16 joypad IDs, including the
diagnostic L3 input. Acquisition checks every actual sampled mask against the
requested history and rejects a mismatch before comparing common music. No
offset search or inferred equality from matching scene origins is allowed.

The Cocoa null-video loop stalled without display callbacks. An original test-only
query core requested the existing fast-forward override to make that loop wake;
this did not change the production core or qualify device playback. Raw-version0
rejection and bounded stalled probes remain preserved. The accepted BSV1 producer
contains zero initial state, no keyboard events and no checkpoints; it does not
establish a public snapshot/replay compatibility contract.

**Transfer:** Test replay start/reset semantics and all queried controls in the
actual frontend. A format producer passing its own decoder is insufficient.
Use a narrow original query fixture when host-loop behavior prevents headless
testing of the ordinary core; keep its evidence separate from game/device proof.
**Source:** [debug record](../../../../debug/resolved/phase07-frontend-input-prefix.md),
[Plan05 checkpoint](07-05-CHECKPOINT.md); pinned RetroArch1.22.2
[replay task](https://github.com/libretro/RetroArch/blob/v1.22.2/tasks/task_movie.c)
and [Cocoa loop](https://github.com/libretro/RetroArch/blob/v1.22.2/ui/drivers/cocoa/cocoa_common.m).

### GN-DEV-L008 — Reuse proven acquisition only through current validators

After the replay repair, four actual audio controls passed. The final visual
integration used a reviewed ignored one-time driver that supplied those exact
trace objects to the unchanged full runner. Every trace was re-read through
current source/contract/schedule, PCM, chip and replay validators before ten fresh
visual roles. All visual and music/fire/release predicates passed. The four
audio windows were not repeated. The continuation took1312.904seconds; this
single observation is integration latency, not emulator speed or a measured
aggregate time-saving benchmark.

**Footguns:** Historical pixels alone cannot refresh current frontend integration.
The frozen calibration report was rejected rather than promoted. Custom reuse
must preserve earlier acquisition identities and label its collection route;
logically related inputs do not justify mixing arbitrary passing reports.
Compare route inputs through the defined scenario horizon, and validate every
captured callback separately; ordinary shutdown may append different tail frames.
Keep private orchestration manifests owner-only and hash-bound.
**Transfer:** Before adding a reusable resume framework, an audited bounded local
driver can test whether acquisition reuse has concrete value. A future maintained
resume mode should earn its complexity through recurring use, keep the same
validators and add stale/mixed-source negative controls. Do not bypass an
integration criterion to avoid a desktop check.
**Source:** [Plan05 summary](07-05-SUMMARY.md); input repair50bfdc45,
source-current actual audio controls plus reviewed custom fresh visual campaign.

### GN-DEV-L009 — Evidence inputs include validators and their source fixtures

Independent review found that the SDK source digest and dirty pathspec omitted
the new replay evaluator and its test. The fix also includes the audio document
now consumed by installed-package qualification. A small temporary-byte mutation
test proves each dependency changes the digest and is included in the collector's
Git dirty query. Identity-only synthetic artifacts are explicitly separate from
runtime correctness evidence.

The literal installed-consumer recipe caught a staged-only diagnostic filename;
actual command execution repaired it. Later full tests caught the same source
missing from temporary documentation fixtures. The source inventory also exposed
one stale CPU-test hash in a second metadata document, while the rights inventory
found missing/stale first-party records. Exact scoped repairs and negative
controls preserved every rejection rather than weakening a gate. Final owned
checks pass79/79; committed-source public checks pass61/61, with frontend not-run.

**Transfer:** When a new validation seam reads a document/helper/source, include
that input in evidence identity and test-fixture construction. Exercise literal
instructions once through the real consumer; passing a similar staged recipe is
not sufficient. Maintain explicit test inventories with current boundary-negative
cases. Prefer a focused failing mutation and re-review to another broad emulator
campaign; administrative identity repairs do not require new device acquisition.
**Source:** [Plan07 summary](07-07-SUMMARY.md),
[review/dispositions](07-REVIEW-DISPOSITION.md); f5e542e7,1c6fa1a7,
72d4f8ed,d597e9ff,dc8a734a. No sibling repository was changed.

## Patterns

### GN-DEV-P001 — Store a queryable, source-linked lesson beside the work

Keep stable IDs, common tags, problem/context, evidence, decision, applicability
and transfer limits in a phase LEARNINGS file, with a root discovery index.
Record measurements with their denominators and distinguish verified changes
from pending proposals. Regenerate the interim extraction after final execution.

**When to use:** Related emulator repositories need eventual meta-discovery without
copying private traces or creating a shared runtime framework prematurely.
**Source:** User request2026-10-24, [root discovery index](../../../../LEARNINGS.md),
[07-05 checkpoint](07-05-CHECKPOINT.md).

### GN-DEV-P002 — Exercise the actual interface headlessly

Use the real native/libretro core with original source-built public fixtures and
bounded callbacks; compare delivered pixels/PCM at emulated boundaries. Use a
small compiled original C core too when testing the ctypes/worker ABI itself.

**When to use:** Distinguishing core, adapter, replay and host faults. Keep mock
contract tests, public fixture evidence and private game observations separate;
only the actual frontend establishes its own renderer/device seam.
**Source:** [07-02 summary](07-02-SUMMARY.md), [07-03 summary](07-03-SUMMARY.md),
[07-05 checkpoint](07-05-CHECKPOINT.md); `f0b9a560`.

### GN-DEV-P003 — Keep capture tooling proportional and private

Reuse the installed frontend recorder and explicit owned output directories,
bounded execution/log/file sizes, exact-format parsers and task-owned cleanup.
Keep raw private evidence local and project only finite generic outcomes.

**When to use:** Private compatibility testing, audio capture and cross-project
lessons. Transfer the technique and original regressions; do not publish game-
derived PCM, pixels, features or media hashes as reusable fixtures.
**Source:** [07-05 checkpoint](07-05-CHECKPOINT.md), [07-05 plan](07-05-PLAN.md),
[07-04 summary](07-04-SUMMARY.md).

## Surprises

### GN-DEV-S001 — A WAV driver need not produce an ordinary .wav file

Pinned RetroArch1.22.2 writes a 56-byte padded native WAV header and can restart
that recorder under its default .mkv filename. Inferring format from an extension
incorrectly rejected valid checked bytes in the first headless replay probe.

**Impact:** Use exact header/format/length checks with a pinned compatibility case,
not a broad permissive parser or a filename assertion. Preserve malformed and
truncated negative controls; do not repair headers to force a passing result.
**Source:** [07-05 checkpoint](07-05-CHECKPOINT.md); `13483f67`, `b6cfbb9c`, `f0b9a560`;
[upstream recorder](https://github.com/libretro/RetroArch/blob/v1.22.2/record/drivers/record_wav.c).

### GN-DEV-S002 — A correct first-frame AV update can restart recording

The first retro_run AV announcement reinitialized the recorder, leaving an empty
startup file and redirecting subsequent PCM. App-level quit could leave the
restarted file unfinalized despite process exit0.

**Impact:** Own restart destinations, require exactly one complete nonempty stream,
use normal runloop shutdown, and preserve failed/unfinalized bytes. Process exit
alone is insufficient capture-completion evidence.
**Source:** [07-05 checkpoint](07-05-CHECKPOINT.md); `4fb59851`, `b6cfbb9c`.

### GN-DEV-S003 — Localized generic logs hid a functioning driver

The generic audio-driver selection message was translated while the CoreAudio3
initialization message was not. An English-only generic regex missed the route.

**Impact:** Prefer actual structured capability/driver evidence when available;
for this pinned build require the driver-owned startup message together with a
separate started-driver observation. Configuration alone remains insufficient.
**Source:** [07-05 checkpoint](07-05-CHECKPOINT.md); `f54572bc`, `13483f67`.


The recovery completed Plan06 using the existing native API: relocated C sound
consumers,32 successful/14 rejected native calls, ordinary full CTest79/79,
clean committed-source public CTest61/61 and ASan/UBSan corpora2/2. Cold builds
exposed existing scratch-directory and chip-linkage inventory assumptions; all
failed receipts were retained before repair. No new dependency or GUI ran.
See [07-06-SUMMARY.md](07-06-SUMMARY.md) for identities, exact scopes, review and
limitations. This is evidence for separating resource scheduling from the true
artifact DAG, not a reason to skip final frontend qualification.
